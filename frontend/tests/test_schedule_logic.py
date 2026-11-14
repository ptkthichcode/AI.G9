import unittest
import datetime

from frontend.schedule_logic import (
    active_task,
    build_schedule,
    credit_minutes,
    scheduled_date_for_task,
)
from core.schedule_logic import (
    build_review_days,
    checkout_eligible_tasks,
    current_study_date,
    plan_calendar_state,
    study_days_status,
    study_schedule_window,
)


class ScheduleLogicTests(unittest.TestCase):
    def setUp(self):
        self.sections = [
            {"id": "SEC_42", "title": "MLP", "pages": "Trang 8-14", "duration": 45, "deducted": False},
            {"id": "SEC_43", "title": "Backpropagation", "pages": "Trang 15-25", "duration": 90, "deducted": False},
        ]

    def test_pareto_uses_half_up_rounding_and_fits_both_tasks_on_day_one(self):
        schedule = build_schedule(self.sections, "tier_2", 90)

        self.assertEqual([task["plan_minutes"] for task in schedule], [29, 59])
        self.assertEqual([task["day"] for task in schedule], [1, 1])
        self.assertEqual([task["status"] for task in schedule], ["active", "active"])
        self.assertEqual(active_task(schedule), schedule[0])

    def test_task_larger_than_daily_budget_splits_and_proportions_pages(self):
        start_date = datetime.date(2026, 11, 14)
        schedule = build_schedule(
            [{"id": "SEC_BIG", "title": "Large section", "pages": "Trang 1-10", "duration": 200}],
            "tier_1",
            90,
            start_date=start_date,
        )

        self.assertEqual([task["plan_minutes"] for task in schedule], [90, 90, 20])
        self.assertEqual([task["day"] for task in schedule], [1, 2, 3])
        self.assertEqual(
            [task["pages"] for task in schedule],
            ["Trang 1-3", "Trang 4-6", "Trang 7-10"],
        )
        self.assertEqual(
            [task["scheduled_date"] for task in schedule],
            ["2026-11-14", "2026-11-15", "2026-11-16"],
        )
        self.assertEqual(schedule[0]["id"], "SEC_BIG_part_01")

    def test_scheduled_date_for_task_uses_today_for_legacy_tasks(self):
        today = datetime.date(2026, 11, 14)

        self.assertEqual(
            scheduled_date_for_task({"scheduled_date": "2026-11-15"}, today),
            datetime.date(2026, 11, 15),
        )
        self.assertEqual(scheduled_date_for_task({}, today), today)
        self.assertEqual(scheduled_date_for_task({"scheduled_date": "invalid"}, today), today)

    def test_shared_study_date_and_schedule_window_partition_four_day_plan(self):
        today = datetime.date(2026, 11, 14)
        schedule = [
            {"id": f"task-{day}", "day": day, "scheduled_date": (today + datetime.timedelta(days=day - 1)).isoformat()}
            for day in range(1, 5)
        ]

        self.assertEqual(current_study_date("2026-11-14"), today)
        window = study_schedule_window(schedule, today)
        self.assertEqual(window["total_tasks"], 4)
        self.assertEqual(window["current_tasks"], [schedule[0]])
        self.assertEqual(window["preview_dates"], [today + datetime.timedelta(days=1), today + datetime.timedelta(days=2)])
        self.assertEqual(window["later_dates"], [today + datetime.timedelta(days=3)])
        self.assertEqual(window["past_dates"], [])

    def test_future_start_date_uses_one_shared_not_started_status_and_full_days(self):
        now = datetime.datetime(2026, 11, 14, 12, 0)
        future_start = datetime.date(2026, 11, 21)
        self.assertEqual(
            plan_calendar_state(future_start, now),
            {
                "status": "NOT_STARTED",
                "today": now.date(),
                "days_until_start": 7,
                "start_date": future_start,
            },
        )
        self.assertEqual(
            plan_calendar_state(future_start, now, day_offset=7)["status"],
            "RUNNING",
        )
        future_schedule = [{
            "id": "future-task",
            "day": 1,
            "scheduled_date": future_start.isoformat(),
            "status": "active",
            "checkout_verified": False,
        }]
        window = study_schedule_window(
            future_schedule, now.date(), start_date=future_start
        )
        self.assertEqual(window["plan_state"]["status"], "NOT_STARTED")
        self.assertEqual(window["current_tasks"], [])
        self.assertEqual(
            checkout_eligible_tasks(
                future_schedule, now.date(), start_date=future_start
            ),
            [],
        )
        self.assertEqual(
            study_days_status(future_schedule, start_date=future_start, now=now),
            [],
        )

        from core.feasibility import available_study_days

        self.assertEqual(
            available_study_days(
                future_start,
                datetime.datetime(2026, 11, 23, 18, 0),
                now=now,
            ),
            3,
        )
        self.assertEqual(
            available_study_days(
                future_start,
                datetime.datetime(2026, 11, 21, 23, 59),
                now=now,
            ),
            1,
        )

    def test_checkout_and_streak_use_verified_tasks_and_never_future_tasks(self):
        today = datetime.date(2026, 11, 14)
        schedule = [
            {"id": "past", "day": 1, "scheduled_date": "2026-11-13", "status": "active", "checkout_verified": True},
            {"id": "today", "day": 2, "scheduled_date": "2026-11-14", "status": "active", "checkout_verified": False},
            {"id": "future", "day": 3, "scheduled_date": "2026-11-15", "status": "active", "checkout_verified": False},
            {"id": "dead", "day": 4, "scheduled_date": "2026-11-12", "status": "dead", "checkout_verified": False},
        ]

        self.assertEqual(
            [task["id"] for task in checkout_eligible_tasks(schedule, today)],
            ["past", "today"],
        )
        self.assertEqual(
            study_days_status(schedule),
            [
                {"day": 1, "checked_out": True},
                {"day": 2, "checked_out": False},
                {"day": 3, "checked_out": False},
                {"day": 4, "checked_out": False},
            ],
        )

    def test_credit_minutes_spills_over_tasks_and_returns_uncredited_overflow(self):
        schedule = build_schedule(self.sections, "tier_2", 90)

        self.assertEqual(credit_minutes(schedule, 40), 0)
        self.assertEqual([task["studied_minutes"] for task in schedule], [29, 11])

        schedule = build_schedule(self.sections, "tier_2", 90)
        self.assertEqual(credit_minutes(schedule, 100), 12)
        self.assertEqual([task["studied_minutes"] for task in schedule], [29, 59])

    def test_credit_starts_at_active_task_and_preserves_section_progress(self):
        schedule = build_schedule(self.sections, "tier_2", 90)
        schedule[0]["studied_minutes"] = 15
        self.assertEqual(credit_minutes(schedule, 20), 0)
        self.assertEqual([task["studied_minutes"] for task in schedule], [29, 6])

        updated = build_schedule(
            self.sections, "tier_2", 90, previous_schedule=schedule
        )
        self.assertEqual([task["studied_minutes"] for task in updated], [29, 6])

    def test_schedule_does_not_apply_difficulty_multiplier_to_ai_minutes(self):
        easy = build_schedule(
            [{"id": "easy", "title": "Easy", "duration": 30, "difficulty": "EASY"}],
            "tier_1",
            90,
        )
        difficult = build_schedule(
            [{"id": "hard", "title": "Hard", "duration": 30, "difficulty": "HARD"}],
            "tier_1",
            90,
        )

        self.assertEqual(easy[0]["plan_minutes"], 30)
        self.assertEqual(difficult[0]["plan_minutes"], 30)

    def test_deducted_sections_do_not_enter_schedule_or_required_minutes(self):
        from core.feasibility import calculate_feasibility

        sections = [
            {"id": "known", "title": "Đã biết", "duration": 40, "deducted": True},
            {"id": "new", "title": "Cần học", "duration": 60, "deducted": False},
        ]
        schedule = build_schedule(sections, "tier_1", 90)
        feasibility = calculate_feasibility(
            sections,
            datetime.datetime(2026, 11, 20, 23, 59),
            90,
            now=datetime.datetime(2026, 11, 14, 12, 0),
        )
        self.assertEqual([task["section_id"] for task in schedule], ["new"])
        self.assertEqual(feasibility["remaining_required_minutes"], 60)

    def test_review_days_cover_only_surplus_days_and_cap_at_constant(self):
        from core.constants import MAX_REVIEW_DAYS

        now = datetime.datetime(2026, 11, 14, 12, 0)
        learning = [{
            "id": "task-1", "section_id": "SEC_01", "day": 1,
            "scheduled_date": "2026-11-14", "task_type": "study",
        }]
        section = {"id": "SEC_01", "title": "Khái niệm", "difficulty": "HARD"}
        questions = [{"id": "q1", "section_id": "SEC_01", "type": "fill_blank"}]

        no_spare = build_review_days(
            learning, [section], now + datetime.timedelta(hours=6), 30,
            questions=questions, now=now,
        )
        self.assertEqual([task["task_type"] for task in no_spare], ["study"])

        one_spare = build_review_days(
            learning, [section], now + datetime.timedelta(days=1), 30,
            questions=questions, now=now,
        )
        reviews = [task for task in one_spare if task["task_type"] == "review"]
        self.assertEqual(len(reviews), 1)
        self.assertEqual(reviews[0]["day"], 2)
        self.assertEqual(reviews[0]["plan_minutes"], 30)
        self.assertEqual(reviews[0]["review_questions"], questions)

        many_spare = build_review_days(
            learning, [section], now + datetime.timedelta(days=10), 30,
            questions=questions, now=now,
        )
        reviews = [task for task in many_spare if task["task_type"] == "review"]
        free = [task for task in many_spare if task["task_type"] == "free"]
        self.assertEqual(len(reviews), MAX_REVIEW_DAYS)
        self.assertEqual(len(free), 3)
        self.assertIn("3 ngày trống", free[0]["title"])

    def test_review_days_follow_all_learning_days(self):
        now = datetime.datetime(2026, 11, 14, 12, 0)
        learning = [
            {"id": f"task-{day}", "day": day, "scheduled_date": f"2026-11-{13 + day}", "task_type": "study"}
            for day in range(1, 4)
        ]
        schedule = build_review_days(
            learning, [], now + datetime.timedelta(days=5), 45, now=now
        )
        reviews = [task for task in schedule if task.get("task_type") == "review"]
        self.assertEqual([task["day"] for task in reviews], [4, 5, 6])


def test_title_case_normalization_preserves_acronyms_and_proper_nouns():
    from core.text import normalize_title_case

    assert normalize_title_case(
        "Cổng Kiểm Tra Tải Nhận Thức & Mục Tiêu Kỳ Vọng"
    ) == "Cổng kiểm tra tải nhận thức & mục tiêu kỳ vọng"
    assert normalize_title_case("Xây Dựng RAG Với AI") == "Xây dựng RAG với AI"
    assert normalize_title_case("Mục tiêu học Pomodoro") == "Mục tiêu học Pomodoro"


if __name__ == "__main__":
    unittest.main()
