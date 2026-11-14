import datetime
import unittest
from core.constants import OVERDUE_GRACE_HOURS
from core.feasibility import evaluate_feasibility_minutes
from core.schedule_logic import (
    plan_calendar_state,
    study_days_status,
    study_schedule_window,
)

from frontend.checkout_logic import (
    apply_overdue,
    build_system_state,
    downgrade_tier,
    reschedule_after_overdue,
    update_streak_after_checkout,
)


class CheckoutLogicTests(unittest.TestCase):
    def test_shared_overdue_threshold_drives_short_deadline_category(self):
        at_threshold = evaluate_feasibility_minutes(
            60, 90, 2, hours_remaining=OVERDUE_GRACE_HOURS
        )
        beyond_threshold = evaluate_feasibility_minutes(
            60, 90, 2, hours_remaining=OVERDUE_GRACE_HOURS + 0.01
        )

        self.assertEqual(at_threshold["matrix_category"], "EASY_SHORT_TIME")
        self.assertEqual(beyond_threshold["matrix_category"], "EASY_LONG_TIME")

    def test_overdue_grace_period_and_verified_tasks(self):
        today = datetime.date(2026, 11, 14)
        now = datetime.datetime(2026, 11, 14, 12, 0)
        yesterday_task = {
            "id": "yesterday",
            "scheduled_date": (today - datetime.timedelta(days=1)).isoformat(),
            "checkout_verified": False,
            "status": "active",
        }
        verified_task = {
            "id": "verified",
            "scheduled_date": (today - datetime.timedelta(days=10)).isoformat(),
            "checkout_verified": True,
            "status": "completed",
        }
        legacy_task = {
            "id": "legacy",
            "checkout_verified": False,
            "status": "active",
        }

        updated = apply_overdue([yesterday_task, verified_task, legacy_task], now)
        self.assertEqual(updated[0]["status"], "active")
        self.assertEqual(updated[1]["status"], "completed")
        self.assertEqual(updated[2]["status"], "active")

        grace_end = datetime.datetime.combine(
            today - datetime.timedelta(days=1), datetime.time(23, 59, 59)
        ) + datetime.timedelta(hours=OVERDUE_GRACE_HOURS)
        at_grace_end = apply_overdue([yesterday_task, verified_task], grace_end)
        self.assertEqual(at_grace_end[0]["status"], "active")
        updated = apply_overdue(
            [yesterday_task, verified_task],
            grace_end + datetime.timedelta(seconds=1),
        )
        self.assertEqual(updated[0]["status"], "dead")
        self.assertEqual(updated[1]["status"], "completed")

    def test_streak_is_credited_once_after_every_task_in_day_is_verified(self):
        schedule = [
            {"id": "a", "day": 1, "checkout_verified": True},
            {"id": "b", "day": 1, "checkout_verified": False},
        ]
        streak = update_streak_after_checkout(schedule, "a", 0, False, None)
        self.assertEqual(streak, (0, False, None))
        future_streak = update_streak_after_checkout(
            schedule,
            "a",
            0,
            False,
            None,
            start_date=datetime.date(2026, 11, 21),
            now=datetime.datetime(2026, 11, 14, 12, 0),
        )
        self.assertEqual(future_streak, (0, False, None))

        schedule[1]["checkout_verified"] = True
        streak = update_streak_after_checkout(schedule, "b", *streak)
        self.assertEqual(streak, (1, True, 1))
        self.assertEqual(update_streak_after_checkout(schedule, "b", *streak), streak)

    def test_streak_uses_scheduled_date_to_distinguish_new_calendar_days(self):
        first_day = [{"id": "a", "day": 1, "scheduled_date": "2026-11-14", "checkout_verified": True}]
        streak = update_streak_after_checkout(first_day, "a", 0, False, None)
        self.assertEqual(streak, (1, True, "2026-11-14"))

        next_day = [{"id": "b", "day": 1, "scheduled_date": "2026-11-15", "checkout_verified": True}]
        next_streak = update_streak_after_checkout(next_day, "b", *streak)
        self.assertEqual(next_streak, (2, True, "2026-11-15"))

    def test_four_day_plan_state_at_days_one_two_four_and_after_overdue(self):
        start = datetime.date(2026, 11, 14)
        schedule = [
            {
                "id": f"task-{day}",
                "day": day,
                "scheduled_date": (start + datetime.timedelta(days=day - 1)).isoformat(),
                "status": "active",
                "checkout_verified": False,
            }
            for day in range(1, 5)
        ]

        day_one = study_schedule_window(schedule, start)
        self.assertEqual([task["id"] for task in day_one["current_tasks"]], ["task-1"])
        self.assertEqual(len(day_one["preview_dates"]), 2)

        schedule[0]["checkout_verified"] = True
        day_two = study_schedule_window(schedule, start + datetime.timedelta(days=1))
        self.assertEqual(day_two["past_dates"], [start])
        self.assertEqual([task["id"] for task in day_two["current_tasks"]], ["task-2"])
        self.assertTrue(study_days_status(schedule)[0]["checked_out"])

        for task in schedule[:3]:
            task["checkout_verified"] = True
        day_four_date = start + datetime.timedelta(days=3)
        day_four = study_schedule_window(schedule, day_four_date)
        self.assertEqual(len(day_four["past_dates"]), 3)
        self.assertEqual([task["id"] for task in day_four["current_tasks"]], ["task-4"])

        overdue_time = datetime.datetime.combine(
            day_four_date, datetime.time(23, 59, 59)
        ) + datetime.timedelta(hours=OVERDUE_GRACE_HOURS, seconds=1)
        overdue_schedule = apply_overdue(schedule, overdue_time)
        self.assertEqual(overdue_schedule[3]["status"], "dead")
        self.assertFalse(study_days_status(overdue_schedule)[3]["checked_out"])

    def test_tier_downgrade(self):
        self.assertEqual(downgrade_tier("tier_1"), "tier_2")
        self.assertEqual(downgrade_tier("TIER_2_PARETO_88_MIN"), "tier_3")
        self.assertEqual(downgrade_tier("tier_3"), "tier_3")

    def test_system_state_uses_feasibility_and_includes_deducted_sections(self):
        now = datetime.datetime(2026, 11, 14, 12, 0)
        session = {
            "document_title": "Bài học mẫu",
            "study_branch": "theory",
            "study_status": "continue",
            "sections": [
                {"id": "4.1", "title": "Nền tảng", "pages": "1-3", "difficulty": "Dễ", "duration": 30, "deducted": True},
                {"id": "4.2", "title": "Chặng hai", "pages": "4-8", "difficulty": "Trung bình", "duration": 60, "deducted": False},
                {"id": "4.3", "title": "Chặng ba", "pages": "9-12", "difficulty": "Khó", "duration": 75, "deducted": False},
            ],
            "deadline_date": (now + datetime.timedelta(hours=23)).date(),
            "deadline_time": (now + datetime.timedelta(hours=23)).time(),
            "daily_time_budget_minutes": 90,
            "target_tier": "TIER_2_PARETO_88_MIN",
            "schedule": [{
                "id": "task-1",
                "day": 1,
                "status": "active",
                "checkout_verified": False,
                "verification_question": "Câu hỏi đang hiển thị?",
            }],
            "checkout_task_id": "task-1",
        }

        state = build_system_state(session, now=now)
        self.assertEqual(
            set(state),
            {
                "plan_status",
                "start_date",
                "days_until_start",
                "document_title",
                "branch",
                "input_state",
                "sections",
                "feasibility_gate",
                "daily_schedule_and_checkout",
            },
        )
        self.assertEqual(state["feasibility_gate"]["remaining_required_minutes"], 135)
        self.assertEqual(state["feasibility_gate"]["user_available_minutes"], 86.25)
        self.assertEqual(state["feasibility_gate"]["matrix_category"], "HARD_SHORT_TIME")
        self.assertTrue(state["feasibility_gate"]["is_tier_1_locked"])
        self.assertTrue(state["sections"][0]["passed"])
        self.assertFalse(state["sections"][1]["passed"])
        self.assertEqual(state["daily_schedule_and_checkout"]["day_1_status"], "ACTIVE")
        self.assertEqual(state["daily_schedule_and_checkout"]["verification_question"], "Câu hỏi đang hiển thị?")

    def test_not_started_plan_cannot_become_overdue_and_transitions_by_shared_clock(self):
        start = datetime.date(2026, 11, 21)
        now = datetime.datetime(2026, 11, 14, 12, 0)
        schedule = [{
            "id": "future-task",
            "day": 1,
            "scheduled_date": start.isoformat(),
            "status": "active",
            "checkout_verified": False,
        }]
        self.assertEqual(
            apply_overdue(schedule, now, start_date=start)[0]["status"],
            "active",
        )
        session = {
            "start_date": start,
            "deadline_date": start + datetime.timedelta(days=1),
            "deadline_time": datetime.time(23, 59),
            "daily_time_budget_minutes": 60,
            "sections": [{"id": "s1", "duration": 30}],
            "schedule": schedule,
            "target_tier": "tier_1",
        }
        state = build_system_state(session, now=now)
        self.assertEqual(state["plan_status"], "NOT_STARTED")
        self.assertEqual(state["days_until_start"], 7)
        self.assertEqual(
            plan_calendar_state(start, now, day_offset=7)["status"],
            "RUNNING",
        )

    def test_reschedule_downgrades_and_keeps_only_unverified_work(self):
        now = datetime.datetime(2026, 11, 14, 12, 0)
        session = {
            "sections": [
                {"id": "verified-section", "title": "Done", "pages": "1", "duration": 30, "deducted": False},
                {"id": "active-section", "title": "Next", "pages": "2-4", "duration": 90, "deducted": False},
            ],
            "deadline_date": now.date() + datetime.timedelta(days=2),
            "deadline_time": datetime.time(23, 59),
            "daily_time_budget_minutes": 90,
            "target_tier": "TIER_1_FULL_120_MIN",
            "schedule": [
                {"id": "verified-section", "section_id": "verified-section", "day": 1, "studied_minutes": 30, "status": "completed", "checkout_verified": True},
                {"id": "active-section", "section_id": "active-section", "day": 1, "studied_minutes": 20, "status": "dead", "checkout_verified": False},
            ],
            "simulated_overdue": True,
            "streak_days": 4,
            "streak_lit": True,
            "streak_last_credited_day": 1,
        }

        rebuilt = reschedule_after_overdue(session, now=now)
        self.assertEqual(session["target_tier"], "TIER_2_PARETO_78_MIN")
        study_tasks = [task for task in rebuilt if task.get("task_type") == "study"]
        review_tasks = [task for task in rebuilt if task.get("task_type") == "review"]
        self.assertTrue(all(task["status"] == "active" for task in study_tasks + review_tasks))
        self.assertTrue(all(not task["checkout_verified"] for task in study_tasks + review_tasks))
        self.assertTrue(all(task["section_id"] == "active-section" for task in study_tasks))
        self.assertEqual(len(review_tasks), 2)
        self.assertEqual(
            [task["scheduled_date"] for task in study_tasks],
            [now.date().isoformat()],
        )
        self.assertEqual(
            [task["scheduled_date"] for task in review_tasks],
            [
                (now.date() + datetime.timedelta(days=1)).isoformat(),
                (now.date() + datetime.timedelta(days=2)).isoformat(),
            ],
        )
        self.assertEqual(sum(task["studied_minutes"] for task in rebuilt), 20)
        self.assertFalse(session["simulated_overdue"])
        self.assertEqual(session["streak_days"], 0)
        self.assertFalse(session["streak_lit"])
        self.assertEqual(session["start_date"], now.date())


if __name__ == "__main__":
    unittest.main()
