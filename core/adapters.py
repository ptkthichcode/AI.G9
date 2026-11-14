"""Data adapters between TV1's normalized roadmap and legacy backend schemas."""

import re


_TO_DISPLAY = {"EASY": "Dễ", "MEDIUM": "Trung bình", "HARD": "Khó"}
_TO_CANONICAL = {
    "DỄ": "EASY",
    "TRUNG BÌNH": "MEDIUM",
    "KHÓ": "HARD",
}
_BRANCH_TO_WIRE = {
    "theory": "BRANCH_A_THEORY",
    "deadline": "BRANCH_B_DEADLINE",
    "BRANCH_A_THEORY": "BRANCH_A_THEORY",
    "BRANCH_B_DEADLINE": "BRANCH_B_DEADLINE",
}
_INPUT_STATE_TO_WIRE = {
    "new": "STATE_1_NEW",
    "STATE_1_NEW": "STATE_1_NEW",
    "continue": "STATE_2_CONTINUE",
    "STATE_2_CONTINUE": "STATE_2_CONTINUE",
    "review": "STATE_3_REVIEW",
    "STATE_3_REVIEW": "STATE_3_REVIEW",
}


def difficulty_to_display(value):
    normalized = str(value or "").strip().upper()
    if normalized in _TO_DISPLAY:
        return _TO_DISPLAY[normalized]
    return _TO_DISPLAY.get(_TO_CANONICAL.get(normalized, "MEDIUM"), "Trung bình")


def difficulty_to_canonical(value):
    normalized = str(value or "").strip().upper()
    if normalized in _TO_DISPLAY:
        return normalized
    return _TO_CANONICAL.get(normalized, "MEDIUM")


def to_backend_sections(sections):
    converted = []
    for section in sections or []:
        if section.get("deducted", section.get("passed", False)):
            continue
        try:
            page_count = max(1, int(section.get("page_count") or section.get("page_count_estimate") or 0))
        except (TypeError, ValueError):
            page_count = 1
        if section.get("pages"):
            import re

            bounds = [int(value) for value in re.findall(r"\d+", str(section["pages"]))]
            if bounds:
                page_count = abs(bounds[-1] - bounds[0]) + 1
        try:
            raw_minutes = section.get(
                "estimated_minutes",
                section.get("minutes", section.get("duration", 1)),
            )
            minutes = max(1, int(float(raw_minutes)))
        except (TypeError, ValueError):
            minutes = 1
        converted.append({
            "section_name": str(section.get("section_name") or section.get("title") or ""),
            "page_count": page_count,
            "difficulty": difficulty_to_display(section.get("difficulty")),
            "estimated_minutes": minutes,
        })
    return converted


def to_backend_quiz_items(quizzes):
    """Convert keyed AI1 options to the legacy list-and-answer-text schema."""
    converted = []
    for quiz in quizzes or []:
        normalized = normalize_quiz(quiz)
        if not normalized:
            continue
        raw_options = normalized["options"]
        keys = sorted(raw_options)
        options = [raw_options[key] for key in keys]
        answer = raw_options.get(normalized["correct_answer"], normalized["correct_answer"])
        converted.append({
            "question_text": normalized["question"],
            "options": options,
            "correct_answer": answer,
        })
    return converted


def normalize_quiz(quiz):
    """Normalize keyed AI1 or list-based legacy quiz options to letter keys."""
    if not isinstance(quiz, dict):
        return None
    raw_options = quiz.get("options") or {}
    if isinstance(raw_options, dict):
        options = {
            str(key).strip().upper(): re.sub(
                rf"^{re.escape(str(key).strip())}[.)]\s*",
                "",
                str(value).strip(),
                flags=re.IGNORECASE,
            )
            for key, value in raw_options.items()
            if str(key).strip() and str(value).strip()
        }
    elif isinstance(raw_options, list):
        options = {
            chr(ord("A") + index): re.sub(
                rf"^{chr(ord('A') + index)}[.)]\s*",
                "",
                str(value).strip(),
                flags=re.IGNORECASE,
            )
            for index, value in enumerate(raw_options[:4])
            if str(value).strip()
        }
    else:
        return None
    options = {
        key: value for key, value in options.items()
        if len(key) == 1 and key.isalpha()
    }
    if len(options) not in {3, 4}:
        return None
    raw_answer = str(quiz.get("correct_answer") or "").strip()
    answer = raw_answer.upper()
    answer_text = re.sub(r"^[A-D][.)]\s*", "", raw_answer, flags=re.IGNORECASE)
    if answer not in options:
        answer = next(
            (
                key for key, value in options.items()
                if value.casefold() == answer_text.casefold()
            ),
            "",
        )
    return {
        **quiz,
        "question": str(quiz.get("question") or quiz.get("question_text") or ""),
        "options": options,
        "correct_answer": answer,
    }


def branch_to_wire(value):
    return _BRANCH_TO_WIRE.get(str(value or "").strip(), "BRANCH_A_THEORY")


def input_state_to_wire(value):
    return _INPUT_STATE_TO_WIRE.get(str(value or "").strip(), "STATE_1_NEW")
