"""Pure helpers for checkout state, overdue handling, and adaptive rescheduling."""

import datetime

from frontend.feasibility_logic import calculate_feasibility, normalize_selected_tier
from frontend.schedule_logic import build_plan_schedule
from core.adapters import branch_to_wire, input_state_to_wire
from core.constants import OVERDUE_GRACE_HOURS
from core.schedule_logic import (
    current_study_date,
    current_study_datetime,
    plan_calendar_state,
    scheduled_date_for_task,
    study_day_is_checked_out,
    tasks_on_same_study_day,
)


def _read(session, key, default=None):
    if hasattr(session, "get"):
        return session.get(key, default)
    return getattr(session, key, default)


def _write(session, key, value):
    if hasattr(session, "__setitem__"):
        session[key] = value
    else:
        setattr(session, key, value)


def apply_overdue(
    schedule, now=None, simulated_overdue=False, start_date=None, day_offset=0
):
    """Return a copied schedule with overdue, unchecked tasks marked dead."""
    now = current_study_datetime(now, day_offset if now is None else 0)
    today = current_study_date(now)
    if (
        start_date is not None
        and not simulated_overdue
        and plan_calendar_state(start_date, today)["status"] == "NOT_STARTED"
    ):
        return [dict(task) if isinstance(task, dict) else task for task in schedule or []]
    updated = []
    for task in schedule or []:
        copied = dict(task) if isinstance(task, dict) else task
        if not isinstance(copied, dict):
            updated.append(copied)
            continue
        if copied.get("checkout_verified"):
            updated.append(copied)
            continue
        overdue_at = (
            datetime.datetime.combine(
                scheduled_date_for_task(copied, today),
                datetime.time(23, 59, 59),
            )
            + datetime.timedelta(hours=OVERDUE_GRACE_HOURS)
        )
        if simulated_overdue or now > overdue_at:
            copied["status"] = "dead"
        updated.append(copied)
    return updated


def update_streak_after_checkout(
    schedule,
    task_id,
    streak_days,
    streak_lit,
    streak_last_credited_day=None,
    start_date=None,
    now=None,
    day_offset=0,
):
    """Credit one streak day only after every task on that schedule day is verified."""
    if start_date is not None and plan_calendar_state(
        start_date, now, day_offset
    )["status"] == "NOT_STARTED":
        return streak_days, streak_lit, streak_last_credited_day
    selected = next(
        (task for task in schedule or [] if str(task.get("id")) == str(task_id)),
        None,
    )
    if not selected:
        return streak_days, streak_lit, streak_last_credited_day

    credited_day = selected.get("scheduled_date") or selected.get("day", 1)
    day_tasks = tasks_on_same_study_day(schedule, selected)
    if (
        not study_day_is_checked_out(day_tasks)
        or str(streak_last_credited_day) == str(credited_day)
    ):
        return streak_days, streak_lit, streak_last_credited_day

    return int(streak_days or 0) + 1, True, credited_day


def downgrade_tier(tier):
    """Move one level down the target ladder, retaining the minimum tier."""
    value = str(tier or "")
    if value == "tier_1" or value.startswith("TIER_1_FULL"):
        return "tier_2"
    if value == "tier_2" or value.startswith("TIER_2_PARETO"):
        return "tier_3"
    return "tier_3"


def _tier_key(selected_tier, feasibility):
    normalized = normalize_selected_tier(selected_tier, feasibility)
    for key, tier_id in feasibility["tier_ids"].items():
        if normalized == tier_id:
            return key
    return "tier_3"


def build_system_state(session, now=None):
    """Build the stable English-keyed state object displayed in the checkout UI."""
    day_offset = int(_read(session, "today_offset_days", 0) or 0)
    now = current_study_datetime(now, day_offset if now is None else 0)
    start_date = _read(session, "start_date", current_study_date(now))
    plan_state = plan_calendar_state(start_date, now)
    sections = _read(session, "sections", []) or []
    deadline_date = _read(session, "deadline_date", current_study_date(now))
    deadline_time = _read(session, "deadline_time", datetime.time(23, 59))
    if isinstance(deadline_date, str):
        try:
            deadline_date = datetime.date.fromisoformat(deadline_date)
        except ValueError:
            deadline_date = current_study_date(now)
    if isinstance(deadline_time, str):
        try:
            deadline_time = datetime.time.fromisoformat(deadline_time)
        except ValueError:
            deadline_time = datetime.time(23, 59)
    deadline_at = datetime.datetime.combine(deadline_date, deadline_time)
    daily_minutes = _read(session, "daily_time_budget_minutes")
    if daily_minutes is None:
        try:
            daily_minutes = round(float(_read(session, "daily_time_budget", 1.5)) * 60)
        except (TypeError, ValueError):
            daily_minutes = 90
    feasibility = calculate_feasibility(
        sections, deadline_at, int(daily_minutes), now=now, start_date=start_date
    )
    selected_tier = normalize_selected_tier(
        _read(session, "target_tier"), feasibility
    )

    difficulty_values = {
        "DỄ": "EASY",
        "EASY": "EASY",
        "TRUNG BÌNH": "MEDIUM",
        "MEDIUM": "MEDIUM",
        "KHÓ": "HARD",
        "HARD": "HARD",
    }
    state_sections = []
    for index, section in enumerate(sections, start=1):
        if not isinstance(section, dict):
            continue
        try:
            section_minutes = max(0, int(float(section.get("duration", 0) or 0)))
        except (TypeError, ValueError):
            section_minutes = 0
        state_sections.append({
            "id": str(section.get("id") or f"SEC_{index:02d}"),
            "title": str(section.get("title") or ""),
            "pages": str(section.get("pages") or "Chưa xác định"),
            "difficulty": difficulty_values.get(
                str(section.get("difficulty") or "").strip().upper(),
                "MEDIUM",
            ),
            "minutes": section_minutes,
            "passed": bool(section.get("deducted", False)),
        })

    schedule = _read(session, "schedule", []) or []
    checkout_task_id = _read(session, "checkout_task_id")
    current_date = current_study_date(now)
    available_tasks = [
        task for task in schedule
        if (
            plan_state["status"] == "RUNNING"
            and (
                scheduled_date_for_task(task, current_date) <= current_date
                or (
                    task.get("task_type") == "review"
                    and task.get("review_started_early")
                )
            )
        )
    ]
    selected_task = next(
        (task for task in available_tasks if str(task.get("id")) == str(checkout_task_id)),
        None,
    )
    if selected_task is None:
        selected_task = next(
            (task for task in available_tasks if not task.get("checkout_verified")),
            None,
        )
    day = selected_task.get("day", 1) if selected_task else 1
    day_tasks = tasks_on_same_study_day(schedule, selected_task) if selected_task else []
    if plan_state["status"] == "NOT_STARTED":
        day_status = "NOT_STARTED"
    elif any(task.get("status") == "dead" for task in day_tasks):
        day_status = "DEAD"
    elif study_day_is_checked_out(day_tasks):
        day_status = "COMPLETED"
    else:
        day_status = "ACTIVE"

    checkout_question = ""
    if selected_task:
        checkout_state = selected_task.get("verbal_check") or {}
        checkout_question = str(
            checkout_state.get("question")
            or selected_task.get("verification_question")
            or (selected_task.get("checkout_mcq") or {}).get("question")
            or ""
        )
    branch = _read(session, "study_branch", "theory")
    study_status = _read(session, "study_status", "new")
    return {
        "plan_status": plan_state["status"],
        "start_date": start_date.isoformat() if hasattr(start_date, "isoformat") else str(start_date),
        "days_until_start": plan_state["days_until_start"],
        "document_title": str(
            _read(session, "document_title")
            or _read(session, "document_title_input")
            or "Tài liệu học tập"
        ),
        "branch": branch_to_wire(branch),
        "input_state": input_state_to_wire(study_status),
        "sections": state_sections,
        "feasibility_gate": {
            "remaining_required_minutes": feasibility["remaining_required_minutes"],
            "user_available_minutes": feasibility["user_available_minutes"],
            "matrix_category": feasibility["matrix_category"],
            "is_tier_1_locked": feasibility["is_tier_1_locked"],
            "selected_tier": selected_tier,
        },
        "daily_schedule_and_checkout": {
            f"day_{day}_status": day_status,
            "verification_question": checkout_question,
        },
    }


def reschedule_after_overdue(session, now=None):
    """Downgrade one tier and rebuild today's active schedule, preserving study minutes."""
    day_offset = int(_read(session, "today_offset_days", 0) or 0)
    now = current_study_datetime(now, day_offset if now is None else 0)
    start_date = _read(session, "start_date", current_study_date(now))
    if (
        plan_calendar_state(start_date, now)["status"] == "NOT_STARTED"
        and not _read(session, "simulated_overdue", False)
    ):
        return _read(session, "schedule", []) or []
    sections = _read(session, "sections", []) or []
    deadline_date = _read(session, "deadline_date", current_study_date(now))
    deadline_time = _read(session, "deadline_time", datetime.time(23, 59))
    feasibility = calculate_feasibility(
        sections,
        datetime.datetime.combine(deadline_date, deadline_time),
        int(_read(session, "daily_time_budget_minutes", 90)),
        now=now,
        start_date=current_study_date(now),
    )
    previous_tier = _read(session, "target_tier")
    lower_tier = downgrade_tier(previous_tier)
    tier_key = _tier_key(lower_tier, feasibility)
    selected_tier = feasibility["tier_ids"][tier_key]

    old_schedule = _read(session, "schedule", []) or []
    verified_ids = {
        str(task.get("id"))
        for task in old_schedule
        if task.get("checkout_verified")
    }
    tasks_by_section = {}
    for task in old_schedule:
        tasks_by_section.setdefault(str(task.get("section_id")), []).append(task)
    verified_sections = {
        section_id
        for section_id, section_tasks in tasks_by_section.items()
        if section_tasks and all(task.get("checkout_verified") for task in section_tasks)
    }
    sections_to_schedule = [
        section for section in sections
        if str(section.get("id")) not in verified_sections
    ]
    unverified_previous_schedule = [
        task for task in old_schedule if not task.get("checkout_verified")
    ]
    review_questions = [
        question
        for task in old_schedule
        if task.get("task_type") == "review"
        for question in task.get("review_questions", [])
    ]
    incorrect_question_ids = [
        question_id
        for task in old_schedule
        if task.get("task_type") == "review"
        for question_id in task.get("incorrect_question_ids", [])
    ]
    _write(session, "start_date", current_study_date(now))
    rebuilt = build_plan_schedule(
        sections_to_schedule,
        selected_tier,
        int(_read(session, "daily_time_budget_minutes", 90)),
        deadline_at=datetime.datetime.combine(deadline_date, deadline_time),
        previous_schedule=unverified_previous_schedule,
        start_date=current_study_date(now),
        review_questions=review_questions,
        incorrect_question_ids=incorrect_question_ids,
        review_sections=sections,
        now=now,
    )
    rebuilt = [
        task for task in rebuilt
        if str(task.get("id")) not in verified_ids
    ]
    for task in rebuilt:
        if task.get("task_type") != "free":
            task["status"] = "active"
            task["checkout_verified"] = False

    _write(session, "target_tier", selected_tier)
    _write(session, "schedule", rebuilt)
    _write(session, "simulated_overdue", False)
    _write(session, "streak_days", 0)
    _write(session, "streak_lit", False)
    _write(session, "streak_last_credited_day", None)
    _write(session, "checkout_task_id", None)
    _write(session, "feasibility_gate", {
        "remaining_required_minutes": feasibility["remaining_required_minutes"],
        "user_available_minutes": feasibility["user_available_minutes"],
        "matrix_category": feasibility["matrix_category"],
        "is_tier_1_locked": feasibility["is_tier_1_locked"],
        "selected_tier": selected_tier,
    })
    return rebuilt
