"""Pure feasibility calculations for the adaptive study flow."""

from datetime import date, datetime
from zoneinfo import ZoneInfo

from core.constants import APP_TIMEZONE, HOURS_PER_DAY, OVERDUE_GRACE_HOURS, TIER_RATIOS
from core.schedule_logic import current_study_datetime, current_study_date

MATRIX_LABELS = {
    "HARD_SHORT_TIME": "Nhóm 1: bài khó · thời gian ngắn (sát hạn)",
    "HARD_LONG_TIME": "Nhóm 2: bài khó · thời gian dài",
    "EASY_SHORT_TIME": "Nhóm 3: bài dễ · thời gian ngắn (sát hạn)",
    "EASY_LONG_TIME": "Nhóm 4: bài dễ · thời gian dài",
}

TIER_PREFIXES = {
    "tier_1": "TIER_1_FULL",
    "tier_2": "TIER_2_PARETO",
    "tier_3": "TIER_3_MVP",
}


def evaluate_feasibility_minutes(
    remaining_required_minutes: int,
    daily_minutes: int,
    days_left: float,
    hours_remaining: float = None,
) -> dict:
    """Evaluate one canonical minute-based load for both API and UI callers."""
    remaining_required = max(0, int(remaining_required_minutes))
    daily_minutes = max(0, int(daily_minutes))
    days_left = max(0.0, float(days_left))
    user_available = daily_minutes * days_left
    short_time = (
        hours_remaining <= OVERDUE_GRACE_HOURS
        if hours_remaining is not None
        else days_left <= 1
    )
    hard_load = remaining_required > user_available
    matrix_category = (
        ("HARD" if hard_load else "EASY")
        + ("_SHORT_TIME" if short_time else "_LONG_TIME")
    )
    tier_minutes = {
        tier: int(remaining_required * TIER_RATIOS[tier] + 0.5)
        for tier in TIER_PREFIXES
    }
    tier_ids = {
        tier: f"{TIER_PREFIXES[tier]}_{tier_minutes[tier]}_MIN"
        for tier in TIER_PREFIXES
    }
    tier_locked = {
        tier: tier_minutes[tier] > user_available
        for tier in TIER_PREFIXES
    }
    tier_lock_reasons = {
        tier: (
            f"Cần {tier_minutes[tier]}p, sức chứa {int(user_available)}p"
            if tier_locked[tier] else ""
        )
        for tier in TIER_PREFIXES
    }
    default_tier = next(
        (tier for tier in TIER_PREFIXES if not tier_locked[tier]),
        "tier_3",
    )
    return {
        "remaining_required_minutes": remaining_required,
        "days_left": days_left,
        "days_available": days_left,
        "user_available_minutes": user_available,
        "tier_minutes": tier_minutes,
        "tier_ids": tier_ids,
        "tier_locked": tier_locked,
        "tier_lock_reasons": tier_lock_reasons,
        "matrix_category": matrix_category,
        "matrix_label": MATRIX_LABELS[matrix_category],
        "is_tier_1_locked": tier_locked["tier_1"],
        "is_tier_3_over_budget": tier_locked["tier_3"],
        "default_selected_tier": default_tier,
    }


def validate_plan_dates(start_date, deadline_at, now=None, day_offset=0):
    """Validate plan dates against the shared app-local calendar clock."""
    if isinstance(start_date, str):
        try:
            start_date = datetime.fromisoformat(start_date).date()
        except ValueError as error:
            raise ValueError("Ngày bắt đầu không hợp lệ.") from error
    if not isinstance(start_date, date) or isinstance(start_date, datetime):
        raise ValueError("Ngày bắt đầu không hợp lệ.")
    now = current_study_datetime(now, day_offset)
    today = current_study_date(now)
    if start_date < today:
        raise ValueError("Ngày bắt đầu không được ở quá khứ.")
    if isinstance(deadline_at, str):
        try:
            deadline_at = datetime.fromisoformat(deadline_at)
        except ValueError as error:
            raise ValueError("Hạn cuối không hợp lệ.") from error
    if not isinstance(deadline_at, datetime):
        raise ValueError("Hạn cuối không hợp lệ.")
    deadline = deadline_at
    if deadline.tzinfo is not None:
        deadline = deadline.astimezone(ZoneInfo(APP_TIMEZONE)).replace(tzinfo=None)
    plan_start = datetime.combine(start_date, datetime.min.time())
    earliest_start = max(now, plan_start)
    if deadline <= earliest_start:
        raise ValueError("Hạn cuối phải sau thời điểm bắt đầu học.")
    return start_date, deadline


def available_study_days(start_date, deadline_at, now=None, day_offset=0):
    """Compute full future-date capacity or the real remaining fraction for today."""
    if isinstance(start_date, str):
        try:
            start_date = datetime.fromisoformat(start_date).date()
        except ValueError as error:
            raise ValueError("Ngày bắt đầu không hợp lệ.") from error
    if isinstance(start_date, datetime):
        start_date = start_date.date()
    if not isinstance(start_date, date):
        raise ValueError("Ngày bắt đầu không hợp lệ.")
    if isinstance(deadline_at, str):
        try:
            deadline_at = datetime.fromisoformat(deadline_at)
        except ValueError as error:
            raise ValueError("Hạn cuối không hợp lệ.") from error
    now = current_study_datetime(now, day_offset)
    if deadline_at.tzinfo is not None:
        deadline_at = deadline_at.astimezone(ZoneInfo(APP_TIMEZONE)).replace(tzinfo=None)
    today = current_study_date(now)
    if start_date > today:
        if deadline_at.date() < start_date:
            return 0.0
        return float((deadline_at.date() - start_date).days + 1)
    available_from = max(now, datetime.combine(start_date, datetime.min.time()))
    return max(0.0, (deadline_at - available_from).total_seconds() / 3600 / HOURS_PER_DAY)


def calculate_feasibility(
    sections,
    deadline_at: datetime,
    daily_minutes: int,
    now: datetime = None,
    start_date=None,
    day_offset=0,
) -> dict:
    """Calculate remaining study load, target durations, and deadline category."""
    now = current_study_datetime(now, day_offset)
    start_date = start_date or current_study_date(now)
    if isinstance(start_date, str):
        try:
            start_date = date.fromisoformat(start_date)
        except ValueError as error:
            raise ValueError("Ngày bắt đầu không hợp lệ.") from error
    elif isinstance(start_date, datetime):
        start_date = start_date.date()
    if not isinstance(start_date, date):
        raise ValueError("Ngày bắt đầu không hợp lệ.")
    sections = sections or []
    remaining_required = sum(
        max(0, int(section.get("duration", 0)))
        for section in sections
        if not section.get("deducted", False)
    )
    if deadline_at.tzinfo is not None:
        deadline_at = deadline_at.astimezone(ZoneInfo(APP_TIMEZONE)).replace(tzinfo=None)
    hours_remaining = max(
        0.0,
        (deadline_at - max(now, datetime.combine(start_date, datetime.min.time()))).total_seconds() / 3600,
    )
    days_left = available_study_days(
        start_date, deadline_at, now=now
    )
    result = evaluate_feasibility_minutes(
        remaining_required,
        daily_minutes,
        days_left,
        hours_remaining=hours_remaining,
    )
    return {
        **result,
        "is_ready": bool(sections),
        "deadline_hours_remaining": hours_remaining,
        "start_date": start_date.isoformat(),
    }


def normalize_selected_tier(selected_tier, feasibility: dict) -> str:
    """Migrate legacy tier keys and move a locked tier-one selection to tier two."""
    selected = str(selected_tier or "")
    tier_key = None
    if selected in TIER_PREFIXES:
        tier_key = selected
    else:
        for key, prefix in TIER_PREFIXES.items():
            if selected.startswith(prefix + "_") or selected == prefix:
                tier_key = key
                break

    if tier_key is None:
        tier_key = feasibility["default_selected_tier"]
    if feasibility.get("tier_locked", {}).get(tier_key, False):
        tier_key = next(
            (
                key for key in TIER_PREFIXES
                if not feasibility.get("tier_locked", {}).get(key, False)
            ),
            "tier_3",
        )
    return feasibility["tier_ids"][tier_key]


def tier_key_for_selection(selected_tier, feasibility: dict) -> str:
    """Resolve a current or legacy selection to its tier key."""
    selected = str(selected_tier or "")
    for key, prefix in TIER_PREFIXES.items():
        if selected == key or selected == prefix or selected == feasibility["tier_ids"][key]:
            return key
        if selected.startswith(prefix + "_"):
            return key
    return feasibility["default_selected_tier"]
