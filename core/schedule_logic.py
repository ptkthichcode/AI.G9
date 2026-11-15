"""Pure-Python helpers for building and updating the study schedule."""

import math
import re
import datetime
from zoneinfo import ZoneInfo

from core.constants import APP_TIMEZONE

from core.constants import MAX_REVIEW_DAYS, TIER_RATIOS
from core.review import review_question_count
from core.text import normalize_title_case


def current_study_datetime(now=None, day_offset=0):
    """Return the app-local current datetime, shifted by a test-only calendar offset."""
    app_timezone = ZoneInfo(APP_TIMEZONE)
    now = now or datetime.datetime.now(app_timezone)
    if now.tzinfo is not None:
        now = now.astimezone(app_timezone).replace(tzinfo=None)
    if not hasattr(now, "date") or not hasattr(now, "tzinfo"):
        raise ValueError("now phải là ngày giờ hợp lệ.")
    return now + datetime.timedelta(days=int(day_offset or 0))


def current_study_date(now=None, day_offset=0):
    """Return the app-local study date from the single shared calendar clock."""
    if isinstance(now, datetime.date) and not isinstance(now, datetime.datetime):
        return now + datetime.timedelta(days=int(day_offset or 0))
    if isinstance(now, str):
        try:
            parsed_date = datetime.date.fromisoformat(now)
        except ValueError:
            raise ValueError("now phải là ngày, ngày giờ hoặc chuỗi ngày ISO hợp lệ.")
        return parsed_date + datetime.timedelta(days=int(day_offset or 0))
    return current_study_datetime(now, day_offset).date()


def plan_calendar_state(start_date, now=None, day_offset=0):
    """Return one canonical plan-start status and its calendar-clock details."""
    if isinstance(start_date, str):
        try:
            start_date = datetime.date.fromisoformat(start_date)
        except ValueError as error:
            raise ValueError("Ngày bắt đầu không hợp lệ.") from error
    if not isinstance(start_date, datetime.date):
        raise ValueError("Ngày bắt đầu không hợp lệ.")
    today = current_study_date(now, day_offset)
    days_until_start = max(0, (start_date - today).days)
    return {
        "status": "NOT_STARTED" if days_until_start else "RUNNING",
        "today": today,
        "days_until_start": days_until_start,
        "start_date": start_date,
    }


def tasks_for_study_date(schedule, study_date):
    """Select tasks mapped to one calendar date, including legacy tasks without dates."""
    study_date = current_study_date(study_date)
    return [
        task for task in schedule or []
        if isinstance(task, dict)
        and task.get("task_type") != "free"
        and scheduled_date_for_task(task, study_date) == study_date
    ]


def study_day_is_checked_out(tasks):
    """A study day is checked only after every task in it has been verified."""
    tasks = list(tasks or [])
    return bool(tasks) and all(bool(task.get("checkout_verified")) for task in tasks)


def tasks_on_same_study_day(schedule, task, fallback_date=None):
    """Return all schedule tasks sharing a task's calendar day or legacy day index."""
    if not isinstance(task, dict):
        return []
    task_date = task.get("scheduled_date")
    if task_date:
        target_date = scheduled_date_for_task(task, current_study_date(fallback_date))
        return [
            item for item in schedule or []
            if isinstance(item, dict)
            and scheduled_date_for_task(item, target_date) == target_date
        ]
    day = str(task.get("day", 1))
    return [
        item for item in schedule or []
        if isinstance(item, dict) and str(item.get("day", 1)) == day
    ]


def study_schedule_window(
    schedule, today=None, preview_days=2, start_date=None, day_offset=0
):
    """Partition a full schedule into past, current, near-future, and later tasks."""
    today = current_study_date(today, day_offset)
    plan_state = (
        plan_calendar_state(start_date, today)
        if start_date is not None else {"status": "RUNNING", "days_until_start": 0}
    )
    tasks_by_date = {}
    for task in schedule or []:
        if not isinstance(task, dict):
            continue
        task_date = scheduled_date_for_task(task, today)
        tasks_by_date.setdefault(task_date, []).append(task)
    preview_end = today + datetime.timedelta(days=max(0, int(preview_days)))
    if plan_state["status"] == "NOT_STARTED":
        return {
            "tasks_by_date": tasks_by_date,
            "past_dates": [],
            "current_tasks": [],
            "preview_dates": [],
            "later_dates": [],
            "total_tasks": sum(len(day_tasks) for day_tasks in tasks_by_date.values()),
            "plan_state": plan_state,
        }
    return {
        "tasks_by_date": tasks_by_date,
        "past_dates": sorted(day for day in tasks_by_date if day < today),
        "current_tasks": tasks_by_date.get(today, []),
        "preview_dates": sorted(
            day for day in tasks_by_date if today < day <= preview_end
        ),
        "later_dates": sorted(day for day in tasks_by_date if day > preview_end),
        "total_tasks": sum(len(day_tasks) for day_tasks in tasks_by_date.values()),
        "plan_state": plan_state,
    }


def checkout_eligible_tasks(
    schedule, today=None, start_date=None, day_offset=0
):
    """Return unchecked or checked tasks dated today or earlier, excluding frozen tasks."""
    today = current_study_date(today)
    if start_date is not None and plan_calendar_state(
        start_date, today, day_offset
    )["status"] == "NOT_STARTED":
        return []
    return [
        task for task in schedule or []
        if isinstance(task, dict)
        and task.get("task_type") != "free"
        and (
            scheduled_date_for_task(task, today) <= today
            or (
                task.get("task_type") == "review"
                and task.get("review_started_early")
            )
        )
        and task.get("status") != "dead"
    ]


def study_days_status(schedule, start_date=None, now=None, day_offset=0):
    """Return each numbered study day with completion based solely on checkout verification."""
    if start_date is not None and plan_calendar_state(
        start_date, now, day_offset
    )["status"] == "NOT_STARTED":
        return []
    tasks_by_day = {}
    for task in schedule or []:
        if not isinstance(task, dict):
            continue
        if task.get("task_type") == "free":
            continue
        try:
            day = max(1, int(task.get("day", 1)))
        except (TypeError, ValueError):
            day = 1
        tasks_by_day.setdefault(day, []).append(task)
    return [
        {
            "day": day,
            "checked_out": study_day_is_checked_out(tasks_by_day.get(day, [])),
        }
        for day in range(1, max(tasks_by_day, default=0) + 1)
    ]


def schedule_day_counts(schedule):
    """Count unique planned learning and review days for compact status labels."""
    counts = {"study_days": set(), "review_days": set()}
    for task in schedule or []:
        if not isinstance(task, dict):
            continue
        task_type = task.get("task_type", "study")
        key = "review_days" if task_type == "review" else "study_days"
        if task_type in {"study", "review"}:
            try:
                counts[key].add(int(task.get("day", 0) or 0))
            except (TypeError, ValueError):
                continue
    return {key: len(days) for key, days in counts.items()}


def _tier_key(selected_tier):
    value = str(selected_tier or "")
    if value.startswith("TIER_1_FULL") or value == "tier_1":
        return "tier_1"
    if value.startswith("TIER_2_PARETO") or value == "tier_2":
        return "tier_2"
    if value.startswith("TIER_3_MVP") or value == "tier_3":
        return "tier_3"
    return "tier_1"


def _page_bounds(value):
    numbers = [int(number) for number in re.findall(r"\d+", str(value or ""))]
    if not numbers:
        return None
    start = numbers[0]
    end = numbers[1] if len(numbers) > 1 else start
    return (min(start, end), max(start, end))


def _page_part_label(page_label, part, part_count, start, end):
    if start is not None and end is not None:
        page_count = end - start + 1
        part_start = start + (page_count * (part - 1) // part_count)
        part_end = start + (page_count * part // part_count) - 1
        if part_end < part_start:
            part_end = part_start
        return f"Trang {part_start}" if part_start == part_end else f"Trang {part_start}-{part_end}"
    return f"Phần {part}/{part_count} · {page_label}"


def _old_tasks_by_section(schedule):
    grouped = {}
    for task in schedule or []:
        if not isinstance(task, dict) or task.get("section_id") is None:
            continue
        try:
            studied = max(0, int(task.get("studied_minutes", 0)))
        except (TypeError, ValueError):
            studied = 0
        preserved = {
            "id": str(task.get("id", "")),
            "studied_minutes": studied,
            "status": task.get("status", "active"),
            "checkout_verified": bool(task.get("checkout_verified", False)),
        }
        for key in (
            "checkout_mcq",
            "verification_question",
            "verbal_check",
            "checkout_success_message",
        ):
            if key in task:
                preserved[key] = task[key]
        grouped.setdefault(str(task["section_id"]), []).append(preserved)
    return grouped


def _goal(tier_key, pages):
    goals = {
        "tier_1": f"Học toàn diện: nắm vững 100% nội dung, hướng tới điểm A/A+ ({pages})",
        "tier_2": f"Chiến thuật Pareto 65%: nắm chắc trọng tâm điểm B/A- ({pages})",
        "tier_3": f"Cứu nét MVP: chỉ nắm công thức và khung sườn cốt lõi để qua môn ({pages})",
    }
    return goals[tier_key]


def build_schedule(
    sections,
    selected_tier,
    daily_budget_minutes,
    previous_schedule=None,
    start_date=None,
):
    """Create sequential day tasks while preserving section-level study progress."""
    tier_key = _tier_key(selected_tier)
    ratio = TIER_RATIOS[tier_key]
    budget = max(1, int(daily_budget_minutes))
    old_by_section = _old_tasks_by_section(previous_schedule)
    if isinstance(start_date, str):
        try:
            start_date = datetime.date.fromisoformat(start_date)
        except ValueError:
            start_date = None
    schedule_start = current_study_date(start_date)
    tasks = []
    current_day = 1
    minutes_today = 0

    for section in sections or []:
        if not isinstance(section, dict) or section.get("deducted", False):
            continue
        section_id = str(section.get("id", len(tasks) + 1))
        try:
            duration = max(0, int(float(section.get("duration", 0))))
        except (TypeError, ValueError):
            duration = 0
        plan_minutes = int(duration * ratio + 0.5)
        if plan_minutes <= 0:
            continue

        page_label = str(section.get("pages") or "Trang chưa xác định")
        page_bounds = _page_bounds(page_label)
        part_count = max(1, math.ceil(plan_minutes / budget))
        part_minutes = []
        remaining = plan_minutes
        while remaining:
            piece = min(budget, remaining)
            part_minutes.append(piece)
            remaining -= piece

        for part_index, part_duration in enumerate(part_minutes, start=1):
            if minutes_today and minutes_today + part_duration > budget:
                current_day += 1
                minutes_today = 0
            start, end = page_bounds if page_bounds else (None, None)
            pages = (
                page_label if part_count == 1
                else _page_part_label(page_label, part_index, part_count, start, end)
            )
            task_id = (
                f"{section_id}_part_{part_index:02d}"
                if part_count > 1 else section_id
            )
            tasks.append({
                "id": task_id,
                "section_id": section_id,
                "day": current_day,
                "scheduled_date": (schedule_start + datetime.timedelta(days=current_day - 1)).isoformat(),
                "title": normalize_title_case(str(section.get("title") or f"Chặng {section_id}")) + (
                    f" (Phần {part_index}/{part_count})" if part_count > 1 else ""
                ),
                "pages": pages,
                "plan_minutes": part_duration,
                "studied_minutes": 0,
                "status": "active",
                "checkout_verified": False,
                "session_goal": _goal(tier_key, pages),
            })
            minutes_today += part_duration

    old_by_id = {
        task["id"]: task
        for task_group in old_by_section.values()
        for task in task_group
    }
    for section_id, old_tasks in old_by_section.items():
        section_tasks = [task for task in tasks if task["section_id"] == section_id]
        old_studied = sum(task["studied_minutes"] for task in old_tasks)
        old_dead = any(task["status"] == "dead" for task in old_tasks)
        for task in section_tasks:
            preserved = old_by_id.get(task["id"])
            studied = min(task["plan_minutes"], old_studied)
            task["studied_minutes"] = studied
            old_studied -= studied
            if old_dead:
                task["status"] = "dead"
            elif preserved and preserved["status"] in {"done", "completed"}:
                task["status"] = (
                    "completed" if preserved.get("checkout_verified")
                    or preserved["status"] == "completed" else "done"
                )
            elif studied >= task["plan_minutes"]:
                task["status"] = "done"
            else:
                task["status"] = "active"
            task["checkout_verified"] = bool(
                preserved and preserved["checkout_verified"]
            )
            if preserved:
                for key in (
                    "checkout_mcq",
                    "verification_question",
                    "verbal_check",
                    "checkout_success_message",
                ):
                    if key in preserved:
                        task[key] = preserved[key]
                if task["checkout_verified"]:
                    task["status"] = "completed"

    return tasks


def available_calendar_days(deadline_at, now=None, start_date=None):
    """Count calendar study dates from today through a future deadline date."""
    now = current_study_datetime(now)
    if isinstance(deadline_at, str):
        deadline_at = datetime.datetime.fromisoformat(deadline_at)
    if deadline_at.tzinfo is not None:
        deadline_at = deadline_at.astimezone(ZoneInfo(APP_TIMEZONE)).replace(tzinfo=None)
    if deadline_at <= now:
        return 0
    start_date = current_study_date(start_date or now)
    return max(0, (deadline_at.date() - start_date).days + 1)


def review_day_capacity(schedule, deadline_at, now=None, start_date=None):
    """Return bounded review days and unassigned calendar dates for a plan."""
    learning_days = max(
        (
            int(task.get("day", 0) or 0)
            for task in schedule or []
            if isinstance(task, dict)
            and task.get("task_type", "study") == "study"
        ),
        default=0,
    )
    planned_start = next(
        (
            scheduled_date_for_task(task, now)
            for task in schedule or []
            if isinstance(task, dict)
            and int(task.get("day", 0) or 0) == 1
            and task.get("task_type", "study") == "study"
        ),
        current_study_date(start_date or now),
    )
    available_days = available_calendar_days(
        deadline_at, now, start_date=planned_start
    )
    spare_days = max(0, available_days - learning_days)
    review_days = min(spare_days, MAX_REVIEW_DAYS)
    return {
        "learning_days": learning_days,
        "available_days": available_days,
        "surplus_days": spare_days,
        "review_days": review_days,
        "free_days": spare_days - review_days,
    }


def build_review_days(
    schedule,
    sections,
    deadline_at,
    daily_budget_minutes,
    questions=None,
    incorrect_question_ids=None,
    now=None,
    start_date=None,
):
    """Append bounded review days after all new-learning days and free dates afterward."""
    now = current_study_datetime(now)
    result = [dict(task) for task in schedule or [] if isinstance(task, dict)]
    study_tasks = [
        task for task in result
        if task.get("task_type", "study") == "study"
    ]
    capacity = review_day_capacity(
        result, deadline_at, now, start_date=start_date
    )
    learning_days = capacity["learning_days"]
    spare_days = capacity["surplus_days"]
    review_count = capacity["review_days"]
    if not spare_days:
        return result

    start_date = next(
        (
            scheduled_date_for_task(task, now)
            for task in study_tasks
            if int(task.get("day", 0) or 0) == 1
        ),
        current_study_date(start_date or now),
    )
    budget = max(1, int(daily_budget_minutes))
    sections_by_id = {
        str(section.get("id")): section
        for section in sections or []
        if isinstance(section, dict) and section.get("id") is not None
    }
    question_list = []
    seen_question_ids = set()
    for item in questions or []:
        if not isinstance(item, dict):
            continue
        question_id = str(item.get("id") or "")
        if question_id in seen_question_ids:
            continue
        question_list.append(dict(item))
        seen_question_ids.add(question_id)
    incorrect_ids = {str(value) for value in incorrect_question_ids or []}
    difficult = sorted(
        sections_by_id.values(),
        key=lambda section: (
            str(section.get("id")) not in {
                str(question.get("section_id"))
                for question in question_list
                if str(question.get("id")) in incorrect_ids
            },
            {"HARD": 0, "KHÓ": 0, "MEDIUM": 1, "TRUNG BÌNH": 1}.get(
                str(section.get("difficulty", "")).upper(), 2
            ),
        ),
    )
    section_ids = [str(section.get("id")) for section in difficult]
    per_day_count = review_question_count(budget)
    reserved_incorrect = (
        {
            str(question.get("id"))
            for question in question_list
            if str(question.get("id")) in incorrect_ids
        }
        if review_count > 1 else set()
    )
    selected_ids = set()

    def select_balanced(pool, limit):
        chosen = []
        section_counts = {}
        difficulty_counts = {}
        while len(chosen) < limit:
            candidates = []
            for question in pool:
                question_id = str(question.get("id") or "")
                if question_id in selected_ids or question in chosen:
                    continue
                section_id = str(question.get("section_id") or "")
                difficulty = str(
                    question.get("difficulty")
                    or sections_by_id.get(section_id, {}).get("difficulty")
                    or "MEDIUM"
                ).upper()
                difficulty = {
                    "DỄ": "EASY",
                    "TRUNG BÌNH": "MEDIUM",
                    "KHÓ": "HARD",
                }.get(difficulty, difficulty)
                candidates.append((
                    section_counts.get(section_id, 0),
                    difficulty_counts.get(difficulty, 0),
                    question,
                ))
            if not candidates:
                break
            _, _, best_question = min(
                candidates, key=lambda item: (item[0], item[1])
            )
            chosen.append(best_question)
            section_id = str(best_question.get("section_id") or "")
            difficulty = str(
                best_question.get("difficulty")
                or sections_by_id.get(section_id, {}).get("difficulty")
                or "MEDIUM"
            ).upper()
            section_counts[section_id] = section_counts.get(section_id, 0) + 1
            difficulty_counts[difficulty] = difficulty_counts.get(difficulty, 0) + 1
        return chosen

    for offset in range(review_count):
        day = learning_days + offset + 1
        if offset == 1 and reserved_incorrect:
            day_questions = [
                question for question in question_list
                if str(question.get("id")) in reserved_incorrect
                and str(question.get("id")) not in selected_ids
            ][:per_day_count]
            selected_ids.update(str(question.get("id") or "") for question in day_questions)
            remaining = per_day_count - len(day_questions)
            if remaining:
                day_questions.extend(select_balanced(question_list, remaining))
        else:
            pool = (
                [
                    question for question in question_list
                    if str(question.get("id")) not in reserved_incorrect
                ]
                if offset == 0 else question_list
            )
            day_questions = select_balanced(pool, per_day_count)
        selected_ids.update(str(question.get("id") or "") for question in day_questions)
        topics = list(dict.fromkeys(
            str(question.get("section_id") or "")
            for question in day_questions
        ))
        result.append({
            "id": f"review_day_{offset + 1:02d}",
            "section_id": "REVIEW",
            "day": day,
            "scheduled_date": (start_date + datetime.timedelta(days=day - 1)).isoformat(),
            "title": "Ôn tập toàn bộ tài liệu (trắc nghiệm + điền từ)",
            "pages": "Toàn bộ tài liệu",
            "plan_minutes": budget,
            "studied_minutes": 0,
            "status": "active",
            "checkout_verified": False,
            "session_goal": "Ôn tập chủ động bằng trắc nghiệm và điền từ.",
            "task_type": "review",
            "review_questions": day_questions,
            "review_topics": topics,
            "review_result": None,
            "incorrect_question_ids": [],
        })

    free_days = spare_days - review_count
    for offset in range(review_count, spare_days):
        day = learning_days + offset + 1
        free_index = offset - review_count
        result.append({
            "id": f"free_day_{offset - review_count + 1:02d}",
            "section_id": "FREE",
            "day": day,
            "scheduled_date": (start_date + datetime.timedelta(days=day - 1)).isoformat(),
            "title": (
                f"Còn {free_days} ngày trống, tự do ôn tập"
                if free_index == 0 else "Ngày trống, tự do ôn tập"
            ),
            "pages": "",
            "plan_minutes": 0,
            "studied_minutes": 0,
            "status": "free",
            "checkout_verified": True,
            "session_goal": "",
            "task_type": "free",
        })
    return result


def build_plan_schedule(
    sections,
    selected_tier,
    daily_budget_minutes,
    deadline_at,
    previous_schedule=None,
    start_date=None,
    review_questions=None,
    incorrect_question_ids=None,
    review_sections=None,
    now=None,
):
    """Build the canonical learning and review schedule used by every UI step."""
    now = current_study_datetime(now)
    study_tasks = build_schedule(
        sections,
        selected_tier,
        daily_budget_minutes,
        previous_schedule=previous_schedule,
        start_date=start_date or current_study_date(now),
    )
    previous_reviews = {
        str(task.get("id")): task
        for task in previous_schedule or []
        if isinstance(task, dict) and task.get("task_type") == "review"
    }
    for task in study_tasks:
        task["task_type"] = "study"
    schedule = build_review_days(
        study_tasks,
        review_sections if review_sections is not None else sections,
        deadline_at,
        daily_budget_minutes,
        questions=review_questions,
        incorrect_question_ids=incorrect_question_ids,
        now=now,
        start_date=start_date or current_study_date(now),
    )
    for task in schedule:
        old = previous_reviews.get(str(task.get("id")))
        if old and task.get("task_type") == "review":
            for key in (
                "checkout_verified", "status", "review_result",
                "incorrect_question_ids", "studied_minutes",
                "review_started_early",
            ):
                if key in old:
                    task[key] = old[key]
            if old.get("review_questions") and old.get("checkout_verified"):
                task["review_questions"] = old["review_questions"]
    return schedule


def active_task(schedule):
    """Return the first task not checked out, or None when no work remains."""
    return next(
        (
            task for task in schedule or []
            if task.get("task_type") != "free"
            and task.get("status") not in {"done", "completed", "dead"}
        ),
        None,
    )


def scheduled_date_for_task(task, fallback_date=None):
    """Return a task's ISO scheduled date, treating legacy tasks as today."""
    fallback_date = current_study_date(fallback_date)
    value = task.get("scheduled_date") if isinstance(task, dict) else None
    try:
        return datetime.date.fromisoformat(str(value))
    except (TypeError, ValueError):
        return fallback_date


def credit_minutes(schedule, minutes):
    """Credit whole minutes in order without exceeding task plans; return overflow."""
    remaining = max(0, int(minutes))
    for task in schedule or []:
        if remaining <= 0:
            break
        if task.get("status") in {"done", "completed", "dead"}:
            continue
        try:
            plan = max(0, int(task.get("plan_minutes", 0)))
            studied = max(0, int(task.get("studied_minutes", 0)))
        except (TypeError, ValueError):
            continue
        addition = min(remaining, max(0, plan - studied))
        task["studied_minutes"] = studied + addition
        remaining -= addition
        if task["studied_minutes"] >= plan and plan > 0:
            task["status"] = "done"
    return remaining


def timer_controls(timer_state, tasks, frozen):
    """Return timer button availability independently from UI or Streamlit state."""
    status = str((timer_state or {}).get("status", "idle"))
    active = status in {"running", "paused", "finished"}
    return {
        "can_start": status == "idle" and not frozen,
        "can_pause": status == "running",
        "can_reset": active,
        "show_pause": status == "running",
        "show_resume": status == "paused",
        "show_start": status in {"idle", "finished"},
    }


def finish_timer_session(state, schedule, reason="checkout"):
    """Credit elapsed whole minutes, then return an idle timer state."""
    state = state if isinstance(state, dict) else {}
    if state.get("status") not in {"running", "paused", "finished"}:
        return state
    total = max(0, int(float(state.get("total_seconds", 0) or 0)))
    remaining = max(0, int(float(state.get("remaining_seconds", total) or 0)))
    elapsed_minutes = max(0, (total - remaining) // 60)
    credited_minutes = max(0, int(float(state.get("credited_seconds", 0) or 0)) // 60)
    new_minutes = max(0, elapsed_minutes - credited_minutes)
    overflow = credit_minutes(schedule, new_minutes)
    state["free_study_minutes"] = max(
        0, int(state.get("free_study_minutes", 0) or 0) + overflow
    )
    mode = state.get("mode") if state.get("mode") in {"pomodoro", "daily_budget"} else "pomodoro"
    duration = (
        state.get("daily_budget_seconds")
        if mode == "daily_budget"
        else state.get("pomodoro_seconds", 25 * 60)
    )
    duration = max(0, int(float(duration or 0)))
    state.update({
        "mode": mode,
        "status": "idle",
        "end_ts": None,
        "remaining_seconds": duration,
        "total_seconds": duration,
        "credited_seconds": 0,
    })
    if not any(
        isinstance(task, dict)
        and task.get("task_type") != "free"
        and task.get("status") not in {"done", "completed", "dead"}
        and not task.get("checkout_verified")
        for task in schedule or []
    ):
        state["mode"] = "pomodoro"
        state["total_seconds"] = max(0, int(float(state.get("pomodoro_seconds", 25 * 60) or 0)))
        state["remaining_seconds"] = state["total_seconds"]
    return state


def is_current_schedule(schedule):
    """Identify the new task schema to safely replace legacy schedule data."""
    required = {
        "id", "section_id", "day", "title", "pages", "plan_minutes",
        "scheduled_date", "studied_minutes", "status", "checkout_verified", "session_goal",
    }
    return isinstance(schedule, list) and all(
        isinstance(task, dict) and required.issubset(task)
        for task in schedule
    )
