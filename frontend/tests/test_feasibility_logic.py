import unittest
from datetime import datetime, timedelta

from frontend.feasibility_logic import (
    calculate_feasibility,
    normalize_selected_tier,
    tier_key_for_selection,
)
from core.feasibility import available_study_days, validate_plan_dates


class FeasibilityLogicTests(unittest.TestCase):
    def test_hard_load_with_23_hours_uses_fractional_day_and_rounds_target_minutes(self):
        now = datetime(2026, 11, 14, 12, 0)
        result = calculate_feasibility(
            [{"duration": 135, "deducted": False}],
            now + timedelta(hours=23),
            90,
            now=now,
        )

        self.assertEqual(result["remaining_required_minutes"], 135)
        self.assertAlmostEqual(result["days_left"], 23 / 24)
        self.assertAlmostEqual(result["user_available_minutes"], 86.25)
        self.assertEqual(result["tier_minutes"], {"tier_1": 135, "tier_2": 88, "tier_3": 47})
        self.assertEqual(result["matrix_category"], "HARD_SHORT_TIME")
        self.assertTrue(result["is_tier_1_locked"])
        self.assertEqual(result["tier_lock_reasons"]["tier_1"], "Cần 135p, sức chứa 86p")

    def test_deducted_sections_are_excluded_and_default_uses_tier_one_when_unlocked(self):
        now = datetime(2026, 11, 14, 12, 0)
        result = calculate_feasibility(
            [
                {"duration": 40, "deducted": True},
                {"duration": 60, "deducted": False},
            ],
            now + timedelta(days=3),
            90,
            now=now,
        )

        self.assertEqual(result["remaining_required_minutes"], 60)
        self.assertEqual(result["default_selected_tier"], "tier_1")
        self.assertEqual(result["matrix_category"], "EASY_LONG_TIME")
        self.assertFalse(result["is_tier_1_locked"])

    def test_locked_legacy_tier_one_is_migrated_to_tier_two(self):
        now = datetime(2026, 11, 14, 12, 0)
        result = calculate_feasibility(
            [{"duration": 135}],
            now + timedelta(hours=23),
            90,
            now=now,
        )

        selected = normalize_selected_tier("tier_1", result)
        self.assertEqual(selected, "TIER_3_MVP_47_MIN")
        self.assertEqual(tier_key_for_selection(selected, result), "tier_3")

    def test_matrix_classifies_all_load_and_deadline_combinations(self):
        now = datetime(2026, 11, 14, 12, 0)
        cases = [
            (135, 23, "HARD_SHORT_TIME"),
            (200, 48, "HARD_LONG_TIME"),
            (60, 23, "EASY_SHORT_TIME"),
            (60, 48, "EASY_LONG_TIME"),
        ]
        for required, hours, expected_category in cases:
            with self.subTest(required=required, hours=hours):
                result = calculate_feasibility(
                    [{"duration": required}],
                    now + timedelta(hours=hours),
                    90,
                    now=now,
                )
                self.assertEqual(result["matrix_category"], expected_category)

    def test_deadline_and_daily_budget_control_all_tier_locks(self):
        now = datetime(2026, 11, 14, 12, 0)
        close = calculate_feasibility(
            [{"duration": 487}], now + timedelta(hours=1), 15, now=now
        )
        self.assertTrue(close["tier_locked"]["tier_1"])
        self.assertTrue(close["tier_locked"]["tier_2"])
        self.assertTrue(close["tier_locked"]["tier_3"])

        far = calculate_feasibility(
            [{"duration": 487}], now + timedelta(days=14), 180, now=now
        )
        self.assertEqual(far["tier_locked"], {
            "tier_1": False, "tier_2": False, "tier_3": False
        })

        medium = calculate_feasibility(
            [{"duration": 200}], now + timedelta(days=2), 90, now=now
        )
        self.assertEqual(medium["tier_locked"], {
            "tier_1": True, "tier_2": False, "tier_3": False
        })

    def test_timezone_aware_deadline_and_empty_document_are_explicit(self):
        from datetime import timezone

        now = datetime(2026, 11, 14, 12, 0, tzinfo=timezone.utc)
        result = calculate_feasibility(
            [], now + timedelta(hours=12), 60, now=now
        )
        self.assertFalse(result["is_ready"])
        self.assertEqual(result["user_available_minutes"], 30)

    def test_start_date_validation_and_capacity_for_today_and_future(self):
        now = datetime(2026, 11, 14, 12, 0)
        today = now.date()
        self.assertAlmostEqual(
            available_study_days(today, now + timedelta(hours=6), now=now),
            0.25,
        )
        self.assertEqual(
            available_study_days(
                today + timedelta(days=7),
                datetime(2026, 11, 23, 18, 0),
                now=now,
            ),
            3,
        )
        self.assertEqual(
            validate_plan_dates(
                today + timedelta(days=7),
                datetime(2026, 11, 21, 23, 0),
                now=now,
            )[0],
            today + timedelta(days=7),
        )
        with self.assertRaisesRegex(ValueError, "không được ở quá khứ"):
            validate_plan_dates(today - timedelta(days=1), now + timedelta(days=2), now=now)
        with self.assertRaisesRegex(ValueError, "phải sau thời điểm"):
            validate_plan_dates(today, now, now=now)
        with self.assertRaisesRegex(ValueError, "phải sau thời điểm"):
            validate_plan_dates(
                today + timedelta(days=1),
                datetime(2026, 11, 15, 0, 0),
                now=now,
            )


if __name__ == "__main__":
    unittest.main()
