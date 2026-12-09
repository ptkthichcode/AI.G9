"""Gateway for in-process AI services or the optional FastAPI backend."""

import os
import logging
from time import perf_counter
from pathlib import Path

import requests

from core.pipeline import (
    ask_assistant as _ask_assistant,
    checkout_generate as _checkout_generate,
    checkout_grade as _checkout_grade,
    parse_document as _parse_document,
    parse_text as _parse_text,
    scan_draft as _scan_draft,
    verbal_generate as _verbal_generate,
    verbal_grade as _verbal_grade,
)
from ai.tv1_parsing_quiz.review_quiz import generate_review_questions as _generate_review_questions
from ai.tv1_parsing_quiz.section_translator import translate_text as _translate_text
from core.review import grade_review_question as _grade_review_question
from core.feasibility import validate_plan_dates as _validate_plan_dates
from core.schedule_logic import build_plan_schedule as _build_plan_schedule

REQUEST_TIMEOUT_SECONDS = 90
log = logging.getLogger(__name__)


def _backend_url():
    return os.environ.get("BACKEND_URL", "").strip().rstrip("/")


def _post(path, *, json_data=None, files=None, expected_type=dict):
    base_url = _backend_url()
    if not base_url:
        raise RuntimeError("BACKEND_URL is not configured")
    try:
        response = requests.post(
            f"{base_url}{path}",
            json=json_data,
            files=files,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        result = response.json()
    except (requests.RequestException, ValueError) as error:
        response = getattr(error, "response", None)
        if response is not None:
            try:
                detail = response.json().get("detail")
            except (ValueError, AttributeError):
                detail = None
            if detail:
                return {"error": str(detail)}
        return {"error": f"Không thể kết nối dịch vụ học tập: {error}"}
    if not isinstance(result, expected_type):
        return {"error": "Dịch vụ học tập trả về dữ liệu không hợp lệ."}
    return result


def parse_document(path):
    if not _backend_url():
        return _parse_document(path)
    try:
        with Path(path).open("rb") as document:
            return _post(
                "/api/v1/parse/document",
                files={"file": (Path(path).name, document)},
            )
    except OSError as error:
        return {"error": f"Không thể mở tài liệu: {error}"}

def merge_roadmaps(named_results):
    """Gộp roadmap của nhiều file; thêm tiền tố F<n>_ để id không trùng."""
    sections = []
    for file_index, (name, result) in enumerate(named_results, start=1):
        prefix = f"F{file_index}_"
        for section in result.get("sections", []):
            merged = dict(section)
            merged["id"] = prefix + str(merged.get("id") or "")
            merged["source_file"] = name
            quizzes = merged.get("quiz") or []
            if isinstance(quizzes, dict):
                quizzes = [quizzes]
            new_quizzes = []
            for quiz in quizzes:
                quiz = dict(quiz)
                if quiz.get("id"):
                    quiz["id"] = prefix + str(quiz["id"])
                quiz["section_id"] = merged["id"]
                new_quizzes.append(quiz)
            merged["quiz"] = new_quizzes
            sections.append(merged)
    names = [name for name, _ in named_results]
    results = [result for _, result in named_results]
    return {
        "document_title": " + ".join(names),
        "filename": " + ".join(names),
        "page_count": sum(int(r.get("page_count") or 0) for r in results),
        "pages_estimated": any(r.get("pages_estimated", True) for r in results),
        "word_count": sum(int(r.get("word_count") or 0) for r in results),
        "sections": sections,
        "source": (
            "fallback"
            if any(r.get("source") == "fallback" for r in results)
            else results[0].get("source", "llm")
        ),
    }


def parse_documents(paths):
    """Parse một hoặc nhiều file rồi gộp thành một roadmap."""
    named_results = []
    for path in paths:
        result = parse_document(path)
        name = Path(path).name
        if result.get("error"):
            return {"error": f"{name}: {result['error']}"}
        named_results.append((name, result))
    if len(named_results) == 1:
        return named_results[0][1]
    return merge_roadmaps(named_results)

def parse_text(title, text):
    if not _backend_url():
        return _parse_text(title, text)
    return _post("/api/v1/parse/text", json_data={"title": title, "text": text})


def scan_draft(assignment_text, draft_text):
    if not _backend_url():
        return _scan_draft(assignment_text, draft_text)
    return _post(
        "/api/v1/plan/draft",
        json_data={"assignment_text": assignment_text, "draft_text": draft_text},
    )


def ask_assistant(question, sections, assignment_text=None, history=None):
    if not _backend_url():
        return (
            _ask_assistant(question, sections, assignment_text, history=history)
            if history
            else _ask_assistant(question, sections, assignment_text)
        )
    payload = {
        "question": question,
        "sections": sections or [],
        "assignment_text": assignment_text,
    }
    if history:
        payload["history"] = history
    return _post(
        "/api/v1/assistant/ask",
        json_data=payload,
    )


def _checkout(branch, stage, **kwargs):
    if not _backend_url():
        service = _checkout_generate if stage == "generate" else _checkout_grade
        return service(branch, **kwargs)
    return _post(
        "/api/v1/checkout",
        json_data={"branch": branch, "stage": stage, "payload": kwargs},
    )


def checkout_generate(branch, **kwargs):
    return _checkout(branch, "generate", **kwargs)


def checkout_grade(branch, **kwargs):
    return _checkout(branch, "grade", **kwargs)


def verbal_generate(**kwargs):
    if not _backend_url():
        return _verbal_generate(**kwargs)
    return _checkout("B", "generate", **kwargs)


def verbal_grade(**kwargs):
    if not _backend_url():
        return _verbal_grade(**kwargs)
    return _checkout("B", "grade", **kwargs)


def generate_review_questions(sections, count):
    if not _backend_url():
        started = perf_counter()
        questions = _generate_review_questions(sections, count)
        log.info("gateway.generate_review_questions_seconds=%.3f", perf_counter() - started)
        return {
            "questions": questions,
            "automatic_fallback": any(
                question.get("source_kind") == "automatic" for question in questions
            ) or getattr(questions, "automatic_fallback", False),
            **({"warning": questions.warning} if getattr(questions, "warning", None) else {}),
        }
    result = _post(
        "/api/v1/review/generate",
        json_data={"sections": sections or [], "count": count},
    )
    if result.get("error"):
        questions = _generate_review_questions(sections, count)
        return {
            "questions": questions,
            "automatic_fallback": True,
            "warning": result["error"],
        }
    return result


def grade_review(question, answer):
    if not _backend_url():
        return {"correct": _grade_review_question(question, answer)}
    return _post(
        "/api/v1/review/grade",
        json_data={"question": question, "answer": answer},
    )


def translate_section(text):
    if not _backend_url():
        return _translate_text(text)
    result = _post("/api/v1/translate/section", json_data={"text": text})
    if result.get("error"):
        return _translate_text(text)
    return result


def validate_plan_dates(start_date, deadline_at, now=None):
    if not _backend_url():
        validated_start, validated_deadline = _validate_plan_dates(
            start_date, deadline_at, now=now
        )
        return {
            "start_date": validated_start.isoformat(),
            "deadline_at": validated_deadline.isoformat(),
        }
    return _post(
        "/api/v1/schedule/validate-dates",
        json_data={
            "start_date": start_date.isoformat(),
            "deadline_at": deadline_at.isoformat(),
            "now": now.isoformat() if now else None,
        },
    )


def check_plan_quota(plans, candidate, exclude_plan_id=None):
    """Validate a candidate plan locally or through the stateless backend."""
    from core.plans import max_quota_for, quota_error_for

    excluded = exclude_plan_id or candidate.get("id")
    if not _backend_url():
        error = quota_error_for(
            plans,
            candidate["start_date"],
            candidate["deadline"],
            float(candidate["daily_time_budget"]) * 60,
            exclude_plan_id=excluded,
        )
        return {
            "allowed": not bool(error),
            "error": error,
            "max_quota": max_quota_for(
                plans,
                candidate["start_date"],
                candidate["deadline"],
                exclude_plan_id=excluded,
            ),
        }
    payload_plans = []
    for plan in plans or []:
        item = dict(plan)
        for field in ("start_date", "deadline"):
            if hasattr(item.get(field), "isoformat"):
                item[field] = item[field].isoformat()
        payload_plans.append(item)
    payload_candidate = dict(candidate)
    for field in ("start_date", "deadline"):
        if hasattr(payload_candidate.get(field), "isoformat"):
            payload_candidate[field] = payload_candidate[field].isoformat()
    return _post(
        "/api/v1/plan/quota-check",
        json_data={
            "plans": payload_plans,
            "candidate": payload_candidate,
            "exclude_plan_id": exclude_plan_id,
        },
    )


def build_plan_schedule(
    sections,
    target_tier,
    daily_minutes,
    *,
    deadline_at,
    previous_schedule=None,
    start_date,
    review_questions=None,
    incorrect_question_ids=None,
    review_sections=None,
    now=None,
    allow_past_start=False,
):
    started = perf_counter()
    if not _backend_url():
        if not allow_past_start:
            _validate_plan_dates(start_date, deadline_at, now=now)
        result = _build_plan_schedule(
            sections,
            target_tier,
            daily_minutes,
            deadline_at=deadline_at,
            previous_schedule=previous_schedule,
            start_date=start_date,
            review_questions=review_questions,
            incorrect_question_ids=incorrect_question_ids,
            review_sections=review_sections,
            now=now,
        )
        log.info("gateway.build_plan_schedule_seconds=%.3f", perf_counter() - started)
        return result
    result = _post(
        "/api/v1/schedule/build-plan",
        json_data={
            "sections": sections or [],
            "target_tier": target_tier,
            "daily_minutes": daily_minutes,
            "start_date": start_date.isoformat(),
            "deadline_at": deadline_at.isoformat(),
            "previous_schedule": previous_schedule or [],
            "review_questions": review_questions or [],
            "incorrect_question_ids": incorrect_question_ids or [],
            "review_sections": review_sections or sections or [],
            "now": now.isoformat() if now else None,
            "allow_past_start": bool(allow_past_start),
        },
        expected_type=list,
    )
    log.info("gateway.build_plan_schedule_seconds=%.3f", perf_counter() - started)
    return result


__all__ = [
    "ask_assistant",
    "checkout_generate",
    "checkout_grade",
    "generate_review_questions",
    "grade_review",
    "build_plan_schedule",
    "validate_plan_dates",
    "check_plan_quota",
    "parse_document",
    "parse_text",
    "scan_draft",
    "verbal_generate",
    "verbal_grade",
]
