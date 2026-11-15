"""Pure helpers for persisted review quizzes."""

import re
import unicodedata
import math


def normalize_fill_answer(value):
    """Normalize whitespace and case without changing Vietnamese spelling."""
    normalized = unicodedata.normalize("NFC", str(value or "")).casefold()
    return re.sub(r"\s+", " ", normalized).strip()


def grade_fill_answer(answer, accepted_answers):
    """Grade a fill answer against its accepted variants without an LLM."""
    normalized = normalize_fill_answer(answer)
    accepted = {
        normalize_fill_answer(value)
        for value in accepted_answers or []
        if normalize_fill_answer(value)
    }
    return bool(normalized and normalized in accepted)


def grade_review_question(question, answer):
    """Grade one persisted MCQ or fill-in-the-blank question."""
    if not isinstance(question, dict):
        return False
    if question.get("type") == "fill_blank":
        return grade_fill_answer(answer, question.get("accepted_answers"))
    if question.get("type") == "multiple_choice":
        return normalize_fill_answer(answer) == normalize_fill_answer(
            question.get("correct_answer")
        )
    return False


def review_question_count(daily_budget_minutes):
    """Return the fixed number of questions in one daily review."""
    from core.constants import REVIEW_QUESTIONS_PER_DAY

    return REVIEW_QUESTIONS_PER_DAY


def review_pass_threshold(total):
    """Return the minimum score required for a review set size."""
    if total <= 0:
        return 0
    from core.constants import REVIEW_PASS_SCORE, REVIEW_QUESTIONS_PER_DAY

    return math.ceil(total * REVIEW_PASS_SCORE / REVIEW_QUESTIONS_PER_DAY)
