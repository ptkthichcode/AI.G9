"""Roadmap orchestration and normalization for document and assignment inputs."""

import math
import re
from pathlib import Path

from ai.llm_client import provider_for
from ai.tv1_parsing_quiz.draft_scanner import scan_draft_progress
from ai.tv1_parsing_quiz.file_reader import _split_into_pages, clean_text, read_document
from ai.tv1_parsing_quiz.knowledge_map import generate_knowledge_map
from ai.tv1_parsing_quiz.quiz_generator import generate_diagnostic_quiz
from core.text import compact_text_for_llm, normalize_title_case


def document_from_text(title, text):
    cleaned = clean_text(text)
    pages = _split_into_pages(cleaned)
    filename = Path(str(title or "Tài liệu nhập trực tiếp")).name
    suffix = Path(filename).suffix.lower()
    return {
        "filename": filename,
        "ext": suffix or ".txt",
        "text": cleaned,
        "pages": pages,
        "page_count": len(pages),
        "pages_estimated": True,
        "word_count": len(cleaned.split()),
    }


def _page_bounds(value, page_count):
    numbers = [int(number) for number in re.findall(r"\d+", str(value or ""))]
    if not numbers:
        return None
    first = min(max(1, numbers[0]), page_count)
    last = min(max(1, numbers[1] if len(numbers) > 1 else first), page_count)
    return min(first, last), max(first, last)


def _page_text(pages, bounds):
    if not pages:
        return ""
    if bounds is None:
        return "\n".join(str(page.get("text", "")) for page in pages)
    first, last = bounds
    return "\n".join(
        str(page.get("text", ""))
        for page in pages
        if first <= int(page.get("page", 0) or 0) <= last
    ).strip()


def _fallback_sections(document):
    pages = document.get("pages") or [{"page": 1, "text": document.get("text", "")}]
    page_count = max(1, len(pages))
    section_count = min(3, page_count)
    sections = []
    for index in range(section_count):
        first = math.floor(index * page_count / section_count) + 1
        last = math.floor((index + 1) * page_count / section_count)
        page_label = str(first) if first == last else f"{first}-{last}"
        content = _page_text(pages, (first, last))
        sections.append({
            "id": f"SEC_{index + 1:02d}",
            "title": f"Phần {index + 1} (trang {page_label})",
            "pages": page_label,
            "difficulty": "MEDIUM",
            "minutes": max(1, (last - first + 1) * 3),
            "passed": False,
            "key_points": _estimate_key_points(content),
            "content": content,
            "quiz": [],
        })
    return sections


def _estimate_key_points(content):
    points = []
    for line in (content or "").splitlines():
        for sentence in re.split(r"(?<=[.!?])\s+", line.strip()):
            point = sentence.strip(" -•\t")
            if len(point) >= 12 and point not in points:
                points.append(point[:220])
            if len(points) >= 3:
                return points
    return points or ["Ôn lại nội dung trọng tâm của phần này."] * 3


def _normalize_quiz(raw, section_id, index):
    if not isinstance(raw, dict):
        return None
    question = str(raw.get("question") or raw.get("question_text") or "").strip()
    options = raw.get("options")
    if isinstance(options, list):
        options = {
            chr(65 + option_index): str(option)
            for option_index, option in enumerate(options[:4])
        }
    if not isinstance(options, dict):
        return None
    normalized_options = {
        str(letter).strip().upper(): str(value).strip()
        for letter, value in options.items()
        if str(letter).strip() and str(value).strip()
    }
    normalized_options = {
        letter: value for letter, value in normalized_options.items()
        if re.fullmatch(r"[A-Z]", letter)
    }
    if len(normalized_options) not in {3, 4} or not question:
        return None
    answer = str(raw.get("correct_answer") or "").strip().upper()
    if answer not in normalized_options:
        answer = next(
            (
                letter for letter, value in normalized_options.items()
                if value.casefold() == str(raw.get("correct_answer") or "").strip().casefold()
            ),
            "",
        )
    if not answer:
        return None
    return {
        "id": str(raw.get("id") or f"{section_id}_Q{index:02d}"),
        "section_id": str(raw.get("section_id") or section_id),
        "question": question,
        "options": normalized_options,
        "correct_answer": answer,
        "explanation": str(raw.get("explanation") or ""),
    }


def _fallback_diagnostic_quizzes(sections):
    """Create document-grounded MCQs when the map exists but quiz generation fails."""
    points = [
        str(point).strip()
        for section in sections
        for point in section.get("key_points", [])
        if str(point).strip()
    ]
    questions = []
    for index, section in enumerate(sections, start=1):
        section_points = [
            str(point).strip()
            for point in section.get("key_points", [])
            if str(point).strip()
        ]
        if not section_points:
            continue
        correct = section_points[0]
        distractors = [
            point for point in points
            if point != correct and point not in section_points
        ][:3]
        while len(distractors) < 2:
            distractors.append("Nội dung này không thuộc phần đang kiểm tra.")
        options = {"A": correct, "B": distractors[0], "C": distractors[1]}
        questions.append({
            "id": f"{section['id']}_Q{index:02d}",
            "section_id": section["id"],
            "question": (
                f"Ý nào phản ánh đúng trọng tâm của phần "
                f"“{section['title']}”?"
            ),
            "options": options,
            "correct_answer": "A",
            "explanation": "Đáp án được lấy từ ý chính đã trích xuất trong tài liệu.",
            "source_kind": "automatic",
        })
    return questions


def build_roadmap(document, provider=None):
    selected_provider = provider if provider is not None else provider_for("ai1")
    pages = document.get("pages") or [{"page": 1, "text": document.get("text", "")}]
    page_count = max(1, int(document.get("page_count") or len(pages)))
    llm_text = compact_text_for_llm(document.get("text", ""), pages=pages)
    raw_map = generate_knowledge_map(
        llm_text,
        page_count,
        provider=selected_provider,
    )
    raw_sections = raw_map.get("sections") if isinstance(raw_map, dict) else None
    if not isinstance(raw_sections, list) or not raw_sections:
        return _roadmap_result(document, _fallback_sections(document), "fallback")

    sections = []
    valid_sections = [item for item in raw_sections if isinstance(item, dict)]
    for index, item in enumerate(valid_sections, start=1):
        section_id = str(item.get("id") or f"SEC_{index:02d}")
        difficulty = str(item.get("difficulty") or "").strip().upper()
        if difficulty not in {"EASY", "MEDIUM", "HARD"}:
            difficulty = "MEDIUM"
        try:
            minutes = int(float(item.get("minutes", 0)))
        except (TypeError, ValueError):
            minutes = 0
        if minutes <= 0:
            minutes = 3
        bounds = _page_bounds(item.get("pages"), page_count) or (1, page_count)
        page_label = (
            str(bounds[0]) if bounds and bounds[0] == bounds[1]
            else f"{bounds[0]}-{bounds[1]}" if bounds
            else "1"
        )
        content = _page_text(pages, bounds)
        key_points = item.get("key_points")
        if not isinstance(key_points, list) or not key_points:
            key_points = _estimate_key_points(content)
        key_points = [str(point).strip() for point in key_points if str(point).strip()]
        while len(key_points) < 3:
            key_points.append(
                f"Ôn lại nội dung trọng tâm {len(key_points) + 1} của chặng này."
            )
        sections.append({
            "id": section_id,
            "title": normalize_title_case(
                str(item.get("title") or f"Chặng kiến thức {index}").strip()
            ),
            "pages": page_label,
            "difficulty": difficulty,
            "minutes": minutes,
            "passed": False,
            "key_points": key_points,
            "content": content,
            "quiz": [],
        })
    if not sections:
        return _roadmap_result(document, _fallback_sections(document), "fallback")

    knowledge_map = {
        "sections": [
            {"id": section["id"], "title": section["title"]}
            for section in sections
        ]
    }
    quiz_result = generate_diagnostic_quiz(
        llm_text,
        knowledge_map,
        num_questions=len(sections),
        provider=selected_provider,
    )
    raw_quizzes = quiz_result.get("quiz", []) if isinstance(quiz_result, dict) else []
    if isinstance(raw_quizzes, list):
        by_section = {section["id"]: section for section in sections}
        for index, item in enumerate(raw_quizzes, start=1):
            if not isinstance(item, dict):
                continue
            quiz = _normalize_quiz(item, str(item.get("section_id") or ""), index)
            if not quiz:
                continue
            target = by_section.get(quiz["section_id"])
            if target is None and index <= len(sections):
                target = sections[index - 1]
                quiz["section_id"] = target["id"]
            if target is not None:
                target["quiz"].append(quiz)
    if not any(section["quiz"] for section in sections):
        for quiz in _fallback_diagnostic_quizzes(sections):
            target = next(
                (section for section in sections if section["id"] == quiz["section_id"]),
                None,
            )
            if target is not None:
                target["quiz"].append(quiz)
    return _roadmap_result(document, sections, "llm")


def _roadmap_result(document, sections, source):
    return {
        "document_title": str(document.get("document_title") or document.get("filename") or "Tài liệu"),
        "filename": str(document.get("filename") or "Tài liệu nhập trực tiếp"),
        "page_count": int(document.get("page_count") or 0),
        "pages_estimated": bool(document.get("pages_estimated", True)),
        "word_count": int(document.get("word_count") or len(str(document.get("text", "")).split())),
        "sections": sections,
        "source": source,
    }


def build_draft_plan(assignment_text, draft_text, provider=None):
    selected_provider = provider if provider is not None else provider_for("ai1")
    result = scan_draft_progress(
        assignment_text or "",
        draft_text or "",
        provider=selected_provider,
    )
    raw_items = result.get("draft_analysis") if isinstance(result, dict) else None
    sections = []
    if isinstance(raw_items, list):
        for index, item in enumerate(raw_items, start=1):
            if not isinstance(item, dict):
                continue
            difficulty = str(item.get("difficulty") or "MEDIUM").strip().upper()
            if difficulty not in {"EASY", "MEDIUM", "HARD"}:
                difficulty = "MEDIUM"
            try:
                minutes = max(1, int(float(item.get("minutes", 0))))
            except (TypeError, ValueError):
                minutes = 60
            sections.append({
                "id": str(item.get("id") or f"REQ_{index:02d}"),
                "title": normalize_title_case(
                    str(item.get("title") or f"Yêu cầu {index}").strip()
                ),
                "pages": "Yêu cầu",
                "difficulty": difficulty,
                "minutes": minutes,
                "passed": bool(item.get("is_completed", False)),
                "feedback": str(item.get("feedback") or ""),
                "content": "",
                "quiz": [],
            })
    return {
        "sections": sections,
        "source": "llm" if sections else "fallback",
        "message": "" if sections else "AI chưa phân tích được đề bài và bản nháp. Vui lòng thử lại.",
    }
