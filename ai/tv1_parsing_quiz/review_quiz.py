"""Generate a persisted mixed review set from the loaded document."""

import json
import logging
import re
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from time import perf_counter

from ai.llm_client import call_llm_json, provider_for
from ai.tv1_parsing_quiz.quiz_generator import generate_diagnostic_quiz
from core.adapters import normalize_quiz
from core.constants import (
    REVIEW_FILL_IN_BLANK_MINUTES,
    REVIEW_MCQ_MINUTES,
    REVIEW_QUESTIONS_PER_DAY,
    VIETNAMESE_CASE_RULE,
)
from core.text import normalize_title_case

log = logging.getLogger(__name__)

_STOPWORDS = {
    "những", "trong", "được", "không", "chính", "người", "thông", "thường",
    "nguyên", "nhưng", "phương", "pháp", "chương", "trình", "việc", "điều",
    "một", "các", "cho", "với", "theo", "này", "đó", "khi", "từ", "của",
}


class ReviewQuestionList(list):
    """List-compatible result carrying generation warnings for local callers."""

    def __init__(self, questions=(), warning=None, automatic_fallback=False):
        super().__init__(questions)
        self.warning = warning
        self.automatic_fallback = automatic_fallback


def _section_difficulty(section):
    value = str(section.get("difficulty") or "").strip().upper()
    return value if value in {"EASY", "MEDIUM", "HARD"} else "MEDIUM"


def _normalize_question(value):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(value or "")).casefold()).strip()


def _question_keys(question):
    text_key = _normalize_question(question.get("question"))
    if question.get("type") == "multiple_choice":
        return {("text", text_key), ("mcq", text_key, _normalize_question(question.get("correct_answer")))}
    return {("text", text_key)}


def _diagnostic_exclusion_keys(sections):
    keys = set()
    for section in sections:
        quizzes = section.get("quizzes")
        quizzes = quizzes if isinstance(quizzes, list) else [section.get("quiz")]
        for raw_quiz in quizzes:
            quiz = normalize_quiz(raw_quiz)
            if not quiz or not quiz.get("question"):
                continue
            keys.add(("text", _normalize_question(quiz["question"])))
            keys.add((
                "mcq",
                _normalize_question(quiz["question"]),
                _normalize_question(
                    quiz["options"].get(quiz.get("correct_answer"))
                ),
            ))
    return keys


def _balance_questions(questions, sections, count):
    section_by_id = {
        str(section.get("id")): section for section in sections
        if section.get("id") is not None
    }
    buckets = {}
    for question in questions:
        section = section_by_id.get(str(question.get("section_id") or ""))
        key = (_section_difficulty(section or {}), str(question.get("section_id") or ""))
        buckets.setdefault(key, []).append(question)
    ordered = []
    while buckets and len(ordered) < count:
        for key in sorted(buckets):
            bucket = buckets.get(key)
            if not bucket:
                buckets.pop(key, None)
                continue
            ordered.append(bucket.pop(0))
            if len(ordered) >= count:
                break
    return ordered


def _fallback_fill_questions(section, start_index, limit, used_keys=None, round_no=1):
    used_keys = used_keys or set()
    content = str(section.get("content") or "")
    sentences = [
        sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", content)
        if len(sentence.split()) >= 5
    ]
    result = []
    seen_answers = set()
    for sentence in sentences:
        terms = [
            match.group() for match in re.finditer(r"\b[\wÀ-ỹ][\wÀ-ỹ0-9.-]{3,}\b", sentence)
            if match.group().casefold() not in _STOPWORDS
            and match.group().casefold() not in seen_answers
        ]
        for answer in sorted(terms, key=lambda item: (any(char.isdigit() for char in item), len(item)), reverse=True):
            seen_answers.add(answer.casefold())
            question_text = re.sub(
                rf"(?<!\w){re.escape(answer)}(?!\w)", "____", sentence,
                count=1, flags=re.IGNORECASE,
            )
            candidate = {"type": "fill_blank", "question": question_text}
            if _question_keys(candidate) & used_keys:
                continue
            result.append({
                "id": f"fill_{section.get('id', 'section')}_d{round_no}_{start_index + len(result):02d}",
                "type": "fill_blank",
                "section_id": str(section.get("id") or ""),
                "question": question_text,
                "accepted_answers": [answer],
                "explanation": f"Thuật ngữ này xuất hiện trong nội dung chặng {section.get('title', '')}.",
                "source": f"Trang {section.get('pages') or 'chưa xác định'} · {section.get('title') or 'Tài liệu'}",
                "source_kind": "automatic",
                "answer_minutes": REVIEW_FILL_IN_BLANK_MINUTES,
                "difficulty": _section_difficulty(section),
            })
            used_keys.update(_question_keys(result[-1]))
            if len(result) >= limit:
                return result
    return result


def _fallback_mcq(sections, count, used_keys=None, round_no=1):
    used_keys = used_keys or set()
    point_pool = [
        (section, str(point).strip())
        for section in sections or []
        for point in section.get("key_points") or []
        if str(point).strip()
    ]
    questions = []
    for section, answer in point_pool:
        distractors = [
            point for other, point in point_pool
            if other.get("id") != section.get("id") and point != answer
        ][:3]
        if len([answer, *distractors]) < 3:
            continue
        candidate = {
            "type": "multiple_choice",
            "question": f"Ý nào được nêu trong chặng {normalize_title_case(section.get('title', ''))}?",
            "correct_answer": answer,
        }
        if _question_keys(candidate) & used_keys:
            continue
        question = {
            "id": f"mcq_{section.get('id', 'section')}_d{round_no}_{len(questions) + 1:02d}",
            **candidate,
            "section_id": str(section.get("id") or ""),
            "options": [answer, *distractors],
            "explanation": "Đáp án được trích từ ý chính trong tài liệu.",
            "source": f"Trang {section.get('pages') or 'chưa xác định'} · {section.get('title') or 'Tài liệu'}",
            "source_kind": "automatic",
            "answer_minutes": REVIEW_MCQ_MINUTES,
            "difficulty": _section_difficulty(section),
        }
        questions.append(question)
        used_keys.update(_question_keys(question))
        if len(questions) >= count:
            break
    return questions


def generate_fill_in_blank_questions(
    sections, count, provider=None, used_keys=None, round_no=1
):
    """Generate document-grounded fill questions with duplicate filtering."""
    sections = [section for section in sections or [] if isinstance(section, dict)]
    used_keys = used_keys if used_keys is not None else set()
    if count <= 0 or not sections:
        return []
    provider = provider if provider is not None else provider_for("ai1")
    material = "\n\n".join(
        f"[{section.get('id')}] {section.get('title')} (trang {section.get('pages')}):\n"
        f"{str(section.get('content') or '')[:2400]}" for section in sections
    )
    exclusion = "\n".join(sorted(key[1] for key in used_keys if key[0] == "text"))
    prompt = (
        f"Tạo tối đa {count} câu điền từ, không lặp hoặc diễn đạt lại các câu sau:\n{exclusion}\n"
        "Mỗi câu có đúng một chỗ trống ____; hỏi khía cạnh khác và trải đều các chặng.\n"
        'Trả JSON {"questions":[{"question":"... ____ ...","section_id":"...","answer":"...",'
        '"accepted_answers":["..."],"hint":"...","explanation":"...","source":"..."}]}.\n'
        f"{VIETNAMESE_CASE_RULE}"
    )
    generated = []
    if provider:
        try:
            started = perf_counter()
            try:
                raw = call_llm_json(prompt=material, system_prompt=prompt, provider=provider, max_tokens=3000)
            finally:
                log.info("review_fill_llm_seconds=%.3f", perf_counter() - started)
            data = json.loads(raw)
            section_by_id = {str(section.get("id")): section for section in sections}
            for item in data.get("questions", []) if isinstance(data, dict) else []:
                if not isinstance(item, dict):
                    continue
                section = section_by_id.get(str(item.get("section_id") or ""))
                question = str(item.get("question") or "").strip()
                answer = str(item.get("answer") or "").strip()
                if not section or question.count("____") != 1 or not answer:
                    continue
                candidate = {"type": "fill_blank", "question": question}
                if _question_keys(candidate) & used_keys:
                    continue
                accepted = item.get("accepted_answers")
                accepted = accepted if isinstance(accepted, list) else []
                generated.append({
                    "id": f"fill_{section['id']}_d{round_no}_{len(generated) + 1:02d}",
                    "type": "fill_blank",
                    "section_id": str(section["id"]),
                    "question": question,
                    "accepted_answers": list(dict.fromkeys([answer, *map(str, accepted)])),
                    "explanation": str(item.get("explanation") or item.get("hint") or ""),
                    "source": str(item.get("source") or f"Trang {section.get('pages')} · {section.get('title')}"),
                    "source_kind": "llm",
                    "answer_minutes": REVIEW_FILL_IN_BLANK_MINUTES,
                    "difficulty": _section_difficulty(section),
                })
                used_keys.update(_question_keys(generated[-1]))
                if len(generated) >= count:
                    break
        except (ValueError, TypeError, KeyError, json.JSONDecodeError):
            generated = []
        except Exception:
            generated = []
    if len(generated) < count:
        for section in sections:
            generated.extend(_fallback_fill_questions(
                section, len(generated) + 1, count - len(generated),
                used_keys=used_keys, round_no=round_no,
            ))
            if len(generated) >= count:
                break
    return generated[:count]


def _round_mcqs(sections, count, provider, used_keys, round_no):
    if count <= 0:
        return []
    used_text = "\n".join(sorted(key[1] for key in used_keys if key[0] == "text"))
    material = "\n\n".join(
        f"[{section.get('id')}] {section.get('title')}:\n{str(section.get('content') or '')[:2400]}"
        for section in sections
    )
    instruction = (
        f"\nĐây là lượt ôn ngày {round_no}. Không được lặp/diễn đạt lại các câu sau; "
        f"hỏi khía cạnh khác, trải đều các chặng:\n{used_text}"
    )
    started = perf_counter()
    try:
        result = generate_diagnostic_quiz(
            material + instruction,
            {"sections": [
                {"id": str(section.get("id") or ""), "title": str(section.get("title") or "")}
                for section in sections
            ]},
            num_questions=count,
            provider=provider,
        )
    finally:
        log.info("review_mcq_llm_seconds=%.3f", perf_counter() - started)
    by_id = {str(section.get("id")): section for section in sections}
    mcqs = []
    for item in result.get("quiz", []) if isinstance(result, dict) else []:
        if not isinstance(item, dict):
            continue
        section = by_id.get(str(item.get("section_id") or ""))
        options = item.get("options")
        if isinstance(options, list):
            options = {chr(65 + i): value for i, value in enumerate(options[:4])}
        if not section or not isinstance(options, dict) or len(options) < 3:
            continue
        answer_key = str(item.get("correct_answer") or "").upper()
        answer = options.get(answer_key)
        question = str(item.get("question") or "").strip()
        candidate = {"type": "multiple_choice", "question": question, "correct_answer": answer}
        if not answer or not question or _question_keys(candidate) & used_keys:
            continue
        question_data = {
            "id": f"mcq_{section['id']}_d{round_no}_{len(mcqs) + 1:02d}",
            **candidate,
            "section_id": str(section["id"]),
            "options": list(options.values()),
            "explanation": str(item.get("explanation") or ""),
            "source": f"Trang {section.get('pages') or 'chưa xác định'} · {section.get('title') or 'Tài liệu'}",
            "source_kind": "llm",
            "answer_minutes": REVIEW_MCQ_MINUTES,
            "difficulty": _section_difficulty(section),
        }
        mcqs.append(question_data)
        used_keys.update(_question_keys(question_data))
        if len(mcqs) >= count:
            break
    if len(mcqs) < count:
        mcqs.extend(_fallback_mcq(
            sections, count - len(mcqs), used_keys=used_keys, round_no=round_no
        ))
    return mcqs[:count]


def generate_review_questions(sections, total_count, provider=None):
    """Create the persisted 60/40 pool in independent five-question day rounds."""
    sections = [section for section in sections or [] if isinstance(section, dict)]
    if total_count <= 0 or not sections:
        return ReviewQuestionList()
    diagnostic_keys = _diagnostic_exclusion_keys(sections)
    round_specs = []
    remaining = total_count
    round_no = 1
    while remaining:
        round_count = min(REVIEW_QUESTIONS_PER_DAY, remaining)
        round_specs.append((round_no, min(3, round_count), min(2, round_count - min(3, round_count))))
        remaining -= round_count
        round_no += 1

    round_results = {day: [] for day, _, _ in round_specs}
    round_started = {day: perf_counter() for day, _, _ in round_specs}
    jobs = {}
    with ThreadPoolExecutor(max_workers=min(4, max(1, len(round_specs) * 2))) as executor:
        for day, mcq_count, fill_count in round_specs:
            base_keys = set(diagnostic_keys)
            jobs[executor.submit(
                _round_mcqs, sections, mcq_count, provider, set(base_keys), day
            )] = day
            jobs[executor.submit(
                generate_fill_in_blank_questions,
                sections, fill_count, provider, set(base_keys), day,
            )] = day
        for future in as_completed(jobs):
            day = jobs[future]
            try:
                round_results[day].extend(future.result())
            except Exception:
                log.exception("review_round_worker_failed day=%s", day)

    questions = []
    automatic_fallback = False
    for day, mcq_count, fill_count in round_specs:
        questions.extend(_balance_questions(
            round_results[day], sections, mcq_count + fill_count
        ))
        log.info(
            "review_round_%s_seconds=%.3f",
            day,
            perf_counter() - round_started[day],
        )

    used_keys = set(diagnostic_keys)
    unique_questions = []
    for question in questions:
        if _question_keys(question) & used_keys:
            continue
        unique_questions.append(question)
        used_keys.update(_question_keys(question))
        if question.get("source_kind") == "automatic":
            automatic_fallback = True
    if len(unique_questions) < total_count:
        for section in sections:
            unique_questions.extend(_fallback_mcq(
                sections, total_count - len(unique_questions),
                used_keys=used_keys, round_no=len(round_specs) + 1,
            ))
            unique_questions.extend(_fallback_fill_questions(
                section, len(unique_questions) + 1,
                total_count - len(unique_questions),
                used_keys=used_keys, round_no=len(round_specs) + 1,
            ))
            if len(unique_questions) >= total_count:
                break
    warning = (
        "Tài liệu không đủ nội dung để tạo thêm câu khác nhau"
        if len(unique_questions) < total_count else None
    )
    return ReviewQuestionList(
        unique_questions[:total_count],
        warning=warning,
        automatic_fallback=automatic_fallback,
    )
