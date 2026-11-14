"""Generate one persisted mixed review set from the loaded document."""

import json
import re

from ai.llm_client import call_llm_json, provider_for
from ai.tv1_parsing_quiz.quiz_generator import generate_diagnostic_quiz
from core.adapters import normalize_quiz
from core.constants import (
    REVIEW_FILL_IN_BLANK_MINUTES,
    REVIEW_MCQ_MINUTES,
    VIETNAMESE_CASE_RULE,
)
from core.text import normalize_title_case

_STOPWORDS = {
    "những", "trong", "được", "không", "chính", "người", "thông", "thường",
    "nguyên", "nhưng", "phương", "pháp", "chương", "trình", "việc", "điều",
    "một", "các", "cho", "với", "theo", "này", "đó", "khi", "từ", "của",
}


def _fallback_fill_questions(section, start_index, limit):
    content = str(section.get("content") or "")
    sentences = [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", content)
        if len(sentence.split()) >= 5
    ]
    result = []
    seen = set()
    for sentence in sentences:
        terms = [
            match.group()
            for match in re.finditer(r"\b[\wÀ-ỹ][\wÀ-ỹ0-9.-]{3,}\b", sentence)
            if match.group().casefold() not in _STOPWORDS
            and match.group().casefold() not in seen
        ]
        for answer in sorted(terms, key=lambda item: (any(char.isdigit() for char in item), len(item)), reverse=True):
            seen.add(answer.casefold())
            question = re.sub(
                rf"(?<!\w){re.escape(answer)}(?!\w)",
                "____",
                sentence,
                count=1,
                flags=re.IGNORECASE,
            )
            if question == sentence:
                continue
            result.append({
                "id": f"fill_{section.get('id', 'section')}_{start_index + len(result):02d}",
                "type": "fill_blank",
                "section_id": str(section.get("id") or ""),
                "question": question,
                "accepted_answers": [answer],
                "explanation": f"Thuật ngữ này xuất hiện trong nội dung chặng {section.get('title', '')}.",
                "source": f"Trang {section.get('pages') or 'chưa xác định'} · {section.get('title') or 'Tài liệu'}",
                "source_kind": "automatic",
                "answer_minutes": REVIEW_FILL_IN_BLANK_MINUTES,
            })
            if len(result) >= limit:
                return result
    return result


def _fallback_mcq(sections, count):
    usable = [section for section in sections or [] if isinstance(section, dict)]
    point_pool = [
        (section, str(point).strip())
        for section in usable
        for point in section.get("key_points") or []
        if str(point).strip()
    ]
    questions = []
    for index, (section, answer) in enumerate(point_pool[:count], start=1):
        distractors = [
            point for other, point in point_pool
            if other.get("id") != section.get("id") and point != answer
        ][:3]
        options = [answer, *distractors]
        if len(options) < 3:
            continue
        questions.append({
            "id": f"mcq_{section.get('id', 'section')}_{index:02d}",
            "type": "multiple_choice",
            "section_id": str(section.get("id") or ""),
            "question": f"Ý nào được nêu trong chặng {normalize_title_case(section.get('title', ''))}?",
            "options": options,
            "correct_answer": answer,
            "explanation": "Đáp án được trích từ ý chính trong tài liệu.",
            "source": f"Trang {section.get('pages') or 'chưa xác định'} · {section.get('title') or 'Tài liệu'}",
            "source_kind": "automatic",
            "answer_minutes": REVIEW_MCQ_MINUTES,
        })
    return questions


def _existing_diagnostic_questions(sections, count):
    if count <= 0:
        return []
    questions = []
    for section in sections or []:
        raw_quizzes = section.get("quizzes")
        if not isinstance(raw_quizzes, list):
            raw_quizzes = [section.get("quiz")]
        for raw_quiz in raw_quizzes:
            quiz = normalize_quiz(raw_quiz)
            if not quiz or not quiz.get("question"):
                continue
            answer = quiz["options"].get(quiz.get("correct_answer"))
            if not answer:
                continue
            questions.append({
                "id": f"mcq_{section.get('id', 'section')}_saved_{len(questions) + 1:02d}",
                "type": "multiple_choice",
                "section_id": str(section.get("id") or ""),
                "question": str(quiz["question"]),
                "options": list(quiz["options"].values()),
                "correct_answer": str(answer),
                "explanation": str(quiz.get("explanation") or ""),
                "source": (
                    f"Trang {section.get('pages') or 'chưa xác định'} · "
                    f"{section.get('title') or 'Tài liệu'}"
                ),
                "source_kind": "automatic",
                "answer_minutes": REVIEW_MCQ_MINUTES,
            })
            if len(questions) >= count:
                return questions
    return questions


def generate_fill_in_blank_questions(sections, count, provider=None):
    """Generate document-grounded fill questions, with a sentence-masking fallback."""
    sections = [section for section in sections or [] if isinstance(section, dict)]
    if count <= 0 or not sections:
        return []
    provider = provider if provider is not None else provider_for("ai1")
    material = "\n\n".join(
        f"[{section.get('id')}] {section.get('title')} (trang {section.get('pages')}):\n"
        f"{str(section.get('content') or '')[:2400]}"
        for section in sections
    )
    prompt = (
        f"Tạo tối đa {count} câu điền từ, chỉ lấy thông tin nguyên văn/đúng nghĩa từ tài liệu.\n"
        "Mỗi câu có đúng một chỗ trống ____ cho thuật ngữ, số liệu hoặc công thức then chốt; "
        "kèm section_id, đáp án, các biến thể chấp nhận, gợi ý ngắn và nguồn trang/chặng.\n"
        'Trả JSON {"questions":[{"question":"... ____ ...","section_id":"...","answer":"...",'
        '"accepted_answers":["..."],"hint":"...","explanation":"...","source":"..."}]}.\n'
        f"{VIETNAMESE_CASE_RULE}"
    )
    generated = []
    if provider:
        try:
            raw = call_llm_json(
                prompt=material,
                system_prompt=prompt,
                provider=provider,
                max_tokens=3000,
            )
            data = json.loads(raw)
            section_by_id = {str(section.get("id")): section for section in sections}
            for index, item in enumerate(data.get("questions", []) if isinstance(data, dict) else [], 1):
                if not isinstance(item, dict):
                    continue
                section = section_by_id.get(str(item.get("section_id") or ""))
                question = str(item.get("question") or "").strip()
                answer = str(item.get("answer") or "").strip()
                if not section or question.count("____") != 1 or not answer:
                    continue
                accepted = item.get("accepted_answers")
                accepted = accepted if isinstance(accepted, list) else []
                generated.append({
                    "id": f"fill_{section['id']}_{index:02d}",
                    "type": "fill_blank",
                    "section_id": str(section["id"]),
                    "question": question,
                    "accepted_answers": list(dict.fromkeys([answer, *map(str, accepted)])),
                    "explanation": str(item.get("explanation") or item.get("hint") or ""),
                    "source": str(item.get("source") or f"Trang {section.get('pages')} · {section.get('title')}"),
                    "source_kind": "llm",
                    "answer_minutes": REVIEW_FILL_IN_BLANK_MINUTES,
                })
                if len(generated) >= count:
                    break
        except (ValueError, TypeError, KeyError):
            generated = []
        except Exception:
            generated = []

    if len(generated) < count:
        for index, section in enumerate(sections, start=1):
            generated.extend(
                _fallback_fill_questions(
                    section,
                    start_index=index,
                    limit=count - len(generated),
                )
            )
            if len(generated) >= count:
                break
    return generated[:count]


def generate_review_questions(sections, total_count, provider=None):
    """Create the persisted 60/40 quiz pool once for a plan."""
    sections = [section for section in sections or [] if isinstance(section, dict)]
    if total_count <= 0 or not sections:
        return []
    fill_count = int(total_count * 0.4 + 0.5)
    mcq_count = total_count - fill_count
    mcqs = _existing_diagnostic_questions(sections, mcq_count)
    remaining_mcq_count = mcq_count - len(mcqs)
    quiz_result = (
        generate_diagnostic_quiz(
            "\n\n".join(str(section.get("content") or "") for section in sections),
            {"sections": [
                {"id": str(section.get("id") or ""), "title": str(section.get("title") or "")}
                for section in sections
            ]},
            num_questions=remaining_mcq_count,
            provider=provider,
        )
        if remaining_mcq_count else {"quiz": []}
    )
    by_id = {str(section.get("id")): section for section in sections}
    for index, item in enumerate(quiz_result.get("quiz", []) if isinstance(quiz_result, dict) else [], 1):
        if not isinstance(item, dict):
            continue
        section = by_id.get(str(item.get("section_id") or ""))
        options = item.get("options")
        if isinstance(options, list):
            options = {chr(65 + offset): value for offset, value in enumerate(options[:4])}
        if not section or not isinstance(options, dict) or len(options) < 3:
            continue
        answer_key = str(item.get("correct_answer") or "").upper()
        answer = options.get(answer_key)
        if not answer:
            continue
        mcqs.append({
            "id": f"mcq_{section['id']}_{index:02d}",
            "type": "multiple_choice",
            "section_id": str(section["id"]),
            "question": str(item.get("question") or ""),
            "options": list(options.values()),
            "correct_answer": str(answer),
            "explanation": str(item.get("explanation") or ""),
            "source": f"Trang {section.get('pages') or 'chưa xác định'} · {section.get('title') or 'Tài liệu'}",
            "source_kind": "llm",
            "answer_minutes": REVIEW_MCQ_MINUTES,
        })
    if len(mcqs) < mcq_count:
        available = _fallback_mcq(sections, mcq_count)
        mcqs.extend(available[:mcq_count - len(mcqs)])

    fills = generate_fill_in_blank_questions(sections, fill_count, provider=provider)
    return (mcqs[:mcq_count] + fills[:fill_count])
