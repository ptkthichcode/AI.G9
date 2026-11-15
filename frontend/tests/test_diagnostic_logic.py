from frontend.diagnostic_logic import (
    apply_diagnostic_result,
    diagnostic_items,
    grade_diagnostic,
    is_diagnostic_locked,
)


def _sections():
    return [
        {
            "title": "Nền tảng",
            "quiz": {
                "question": "Một cộng một bằng?",
                "options": {"A": "1", "B": "2", "C": "3"},
                "correct_answer": "B",
                "explanation": "Phép cộng cơ bản.",
            },
        },
        {
            "title": "Nâng cao",
            "quiz": {
                "question": "Hai cộng hai bằng?",
                "options": {"A": "3", "B": "4", "C": "5"},
                "correct_answer": "B",
            },
        },
    ]


def test_diagnostic_is_graded_once_and_applied_to_sections():
    sections = _sections()
    items = diagnostic_items(sections)

    result = grade_diagnostic(items, ["B. 2", "A. 3"])
    assert result["score"] == 1
    assert result["total"] == 2
    apply_diagnostic_result(sections, result)

    assert sections[0]["deducted"] is True
    assert sections[1]["deducted"] is False
    assert sections[0]["diagnostic_result"]["correct"] is True
    assert sections[1]["diagnostic_result"]["correct"] is False
    assert is_diagnostic_locked(sections)
