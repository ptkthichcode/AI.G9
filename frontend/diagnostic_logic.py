"""Pure helpers for the one-shot diagnostic test in step 1."""

from core.adapters import normalize_quiz


def diagnostic_items(sections):
    """Return normalized diagnostic questions with their section indexes."""
    items = []
    for section_index, section in enumerate(sections or []):
        quizzes = section.get("quizzes") or []
        quiz = quizzes[0] if quizzes else section.get("quiz")
        quiz = normalize_quiz(quiz)
        if quiz and quiz.get("question"):
            items.append({
                "section_index": section_index,
                "section_title": section.get("title", ""),
                "question": quiz["question"],
                "options": quiz["options"],
                "correct_answer": quiz["correct_answer"],
                "explanation": quiz.get("explanation", ""),
            })
    return items


def grade_diagnostic(items, answers):
    """Grade all diagnostic answers and return score plus per-question details."""
    details = []
    for item, answer in zip(items or [], answers or []):
        selected = (answer or "").split(".", 1)[0].strip().upper()
        correct = selected == str(item.get("correct_answer") or "").upper()
        details.append({
            "section_index": item["section_index"],
            "question": item["question"],
            "selected_answer": selected,
            "correct_answer": item["correct_answer"],
            "correct": correct,
            "explanation": item.get("explanation", ""),
        })
    return {
        "score": sum(detail["correct"] for detail in details),
        "total": len(details),
        "details": details,
    }


def apply_diagnostic_result(sections, result):
    """Persist diagnostic result on sections and mark correct sections deducted."""
    details_by_section = {
        detail["section_index"]: detail
        for detail in result.get("details", [])
    }
    for section_index, section in enumerate(sections or []):
        detail = details_by_section.get(section_index)
        if detail is None:
            continue
        section["diagnostic_result"] = {
            "correct": detail["correct"],
            "selected_answer": detail["selected_answer"],
            "correct_answer": detail["correct_answer"],
            "explanation": detail["explanation"],
        }
        section["deducted"] = bool(detail["correct"])
    return sections


def is_diagnostic_locked(sections):
    """Return whether a submitted diagnostic result is persisted."""
    return any(
        isinstance(section.get("diagnostic_result"), dict)
        for section in sections or []
    )
