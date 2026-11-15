"""Process-local cache for generated review question pools."""

import hashlib
import json
import threading

from core.constants import REVIEW_QUESTIONS_PER_DAY

_CACHE = {}
_LOCK = threading.Lock()


def review_cache_key(sections):
    payload = []
    for section in sections or []:
        quizzes = section.get("quizzes")
        quizzes = quizzes if isinstance(quizzes, list) else [section.get("quiz")]
        diagnostic = []
        for quiz in quizzes:
            if not isinstance(quiz, dict):
                continue
            diagnostic.append({
                "question": quiz.get("question"),
                "correct_answer": quiz.get("correct_answer"),
                "accepted_answers": quiz.get("accepted_answers"),
            })
        payload.append({
            "id": section.get("id"),
            "title": section.get("title"),
            "content": section.get("content"),
            "diagnostic": diagnostic,
        })
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def get_review_questions(sections, total_count):
    if total_count <= 0:
        return None
    with _LOCK:
        questions = _CACHE.get(review_cache_key(sections))
        count = (
            (total_count + REVIEW_QUESTIONS_PER_DAY - 1)
            // REVIEW_QUESTIONS_PER_DAY
        ) * REVIEW_QUESTIONS_PER_DAY
        if not questions or len(questions) < count:
            return None
        return list(questions[:count])


def put_review_questions(sections, questions, *, warning=None, automatic_fallback=False):
    if not questions or warning or automatic_fallback:
        return
    with _LOCK:
        _CACHE[review_cache_key(sections)] = list(questions)
