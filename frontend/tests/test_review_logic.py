import datetime

from core.review import grade_fill_answer, grade_review_question
from core.schedule_logic import build_plan_schedule


def test_fill_answer_grading_is_case_and_whitespace_insensitive():
    question = {
        "type": "fill_blank",
        "accepted_answers": ["machine learning", "ML"],
    }

    assert grade_fill_answer("  MACHINE   LEARNING ", question["accepted_answers"])
    assert grade_review_question(question, "ml")
    assert not grade_review_question(question, "deep learning")


def test_schedule_keeps_persisted_review_questions_after_reload():
    now = datetime.datetime(2026, 11, 14, 12, 0)
    sections = [
        {
            "id": "SEC_01",
            "title": "Học máy",
            "pages": "Trang 1-3",
            "duration": 30,
            "content": "Nội dung nguồn",
        }
    ]
    questions = [{
        "id": "q1",
        "type": "fill_blank",
        "section_id": "SEC_01",
        "question": "Học máy ____.",
        "accepted_answers": ["tự động"],
        "source": "Trang 1 · Học máy",
    }]
    original = build_plan_schedule(
        sections,
        "tier_1",
        60,
        now + datetime.timedelta(days=3),
        review_questions=questions,
        now=now,
    )
    restored = build_plan_schedule(
        sections,
        "tier_1",
        60,
        now + datetime.timedelta(days=3),
        previous_schedule=original,
        review_questions=[
            question
            for task in original
            for question in task.get("review_questions", [])
        ],
        now=now,
    )

    original_questions = [
        question for task in original
        if task.get("task_type") == "review"
        for question in task["review_questions"]
    ]
    restored_questions = [
        question for task in restored
        if task.get("task_type") == "review"
        for question in task["review_questions"]
    ]
    assert original_questions == restored_questions


def test_incorrect_questions_are_prioritized_on_later_review_days():
    now = datetime.datetime(2026, 11, 14, 12, 0)
    schedule = build_plan_schedule(
        [{"id": "SEC_01", "title": "Nền tảng", "duration": 30}],
        "tier_1",
        15,
        now + datetime.timedelta(days=4),
        review_questions=[
            {"id": f"q{index}", "section_id": "SEC_01"}
            for index in range(12)
        ],
        incorrect_question_ids=["q11"],
        now=now,
    )
    review_days = [
        task for task in schedule if task.get("task_type") == "review"
    ]

    assert len(review_days) == 3
    assert review_days[1]["review_questions"][0]["id"] == "q11"
