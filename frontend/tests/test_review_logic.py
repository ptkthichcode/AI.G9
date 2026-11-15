import datetime

from core.constants import REVIEW_PASS_SCORE
from core.review import (
    grade_fill_answer,
    grade_review_question,
    review_pass_threshold,
)
from core.schedule_logic import build_plan_schedule, build_review_days
from frontend.checkout_logic import update_streak_after_checkout


def test_fill_answer_grading_is_case_and_whitespace_insensitive():
    question = {
        "type": "fill_blank",
        "accepted_answers": ["machine learning", "ML"],
    }

    assert grade_fill_answer("  MACHINE   LEARNING ", question["accepted_answers"])
    assert grade_review_question(question, "ml")
    assert not grade_review_question(question, "deep learning")


def test_review_pass_threshold_is_four_of_five():
    questions = [
        {"type": "multiple_choice", "correct_answer": "A"}
        for _ in range(5)
    ]
    answers = ["A", "A", "A", "A", "B"]
    score = sum(
        grade_review_question(question, answer)
        for question, answer in zip(questions, answers)
    )
    assert score == 4
    assert score >= REVIEW_PASS_SCORE


def test_review_pass_threshold_scales_for_one_to_ten_questions():
    assert [review_pass_threshold(total) for total in range(1, 11)] == [
        1, 2, 3, 4, 4, 5, 6, 7, 8, 8
    ]
    assert review_pass_threshold(0) == 0


def test_review_three_of_five_does_not_pass_or_credit_streak():
    questions = [
        {"type": "multiple_choice", "correct_answer": "A"}
        for _ in range(5)
    ]
    answers = ["A", "A", "A", "B", "B"]
    score = sum(
        grade_review_question(question, answer)
        for question, answer in zip(questions, answers)
    )
    assert score == 3
    assert score < REVIEW_PASS_SCORE
    schedule = [{
        "id": "review_day_01",
        "day": 1,
        "task_type": "review",
        "checkout_verified": False,
    }]
    assert update_streak_after_checkout(
        schedule, "review_day_01", 0, False, None
    ) == (0, False, None)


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


def test_incorrect_generated_question_is_reused_on_second_review_day():
    now = datetime.datetime(2026, 11, 14, 12, 0)
    learning = [{
        "id": "study-1",
        "section_id": "SEC_01",
        "day": 1,
        "scheduled_date": "2026-11-14",
        "task_type": "study",
    }]
    incorrect_id = "mcq_SEC_01_d1_01"
    questions = [
        {"id": incorrect_id, "section_id": "SEC_01", "type": "multiple_choice"},
        {"id": "fill_SEC_01_d1_01", "section_id": "SEC_01", "type": "fill_blank"},
        {"id": "mcq_SEC_01_d1_02", "section_id": "SEC_01", "type": "multiple_choice"},
        {"id": "fill_SEC_01_d1_02", "section_id": "SEC_01", "type": "fill_blank"},
        {"id": "mcq_SEC_01_d1_03", "section_id": "SEC_01", "type": "multiple_choice"},
    ]

    schedule = build_review_days(
        learning,
        [{"id": "SEC_01", "title": "Nền tảng"}],
        now + datetime.timedelta(days=2),
        30,
        questions=questions,
        incorrect_question_ids=[incorrect_id],
        now=now,
    )
    reviews = [task for task in schedule if task["task_type"] == "review"]

    assert incorrect_id not in {
        question["id"] for question in reviews[0]["review_questions"]
    }
    assert incorrect_id in {
        question["id"] for question in reviews[1]["review_questions"]
    }
