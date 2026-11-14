"""Pure helpers for persisted review quizzes."""

import re
import unicodedata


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
    """Fit approximately 60/40 MCQ/fill questions into one review budget."""
    from core.constants import REVIEW_FILL_IN_BLANK_MINUTES, REVIEW_MCQ_MINUTES

    cost = 0.6 * REVIEW_MCQ_MINUTES + 0.4 * REVIEW_FILL_IN_BLANK_MINUTES
    return max(1, int(max(1, daily_budget_minutes) / cost))
