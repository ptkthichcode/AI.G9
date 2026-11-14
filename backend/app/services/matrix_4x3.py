"""Compatibility adapter from the legacy API schedule to shared core scheduling."""

import math
import datetime
from typing import List

from backend.app.schemas import DailySchedule, DocumentSection, TaskItem
from core.adapters import difficulty_to_canonical
from core.constants import POMODORO_MINUTES
from core.schedule_logic import build_plan_schedule, current_study_datetime


def generate_matrix_schedule(
    sections: List[DocumentSection],
    days_left: int,
) -> List[DailySchedule]:
    """Keep the legacy response while using the shared minute-based scheduler."""
    if days_left <= 0:
        return []

    normalized = [
        {
            "id": f"SEC_{index:02d}",
            "title": section.section_name,
            "pages": f"1-{max(1, int(section.page_count))}",
            "difficulty": difficulty_to_canonical(section.difficulty),
            "duration": max(1, int(section.estimated_minutes)),
            "deducted": bool(section.deducted),
            "content": section.content,
            "key_points": section.key_points,
        }
        for index, section in enumerate(sections or [], start=1)
    ]
    total_minutes = sum(
        section["duration"] for section in normalized if not section["deducted"]
    )
    daily_budget = max(POMODORO_MINUTES, math.ceil(total_minutes / days_left))
    now = current_study_datetime()
    deadline_at = datetime.datetime.combine(
        now.date() + datetime.timedelta(days=days_left - 1),
        datetime.time(23, 59),
    )
    tasks = build_plan_schedule(
        normalized,
        selected_tier="tier_1",
        daily_budget_minutes=daily_budget,
        deadline_at=deadline_at,
        start_date=now.date(),
        review_sections=normalized,
        now=now,
    )
    tasks_by_day = {}
    for task in tasks:
        tasks_by_day.setdefault(task["day"], []).append(
            TaskItem(
                task_name=task["title"],
                page_reference=task["pages"],
                duration_minutes=task["plan_minutes"],
                scheduled_date=task.get("scheduled_date"),
                is_gray_dead_task=task.get("status") == "dead",
                task_type=task.get("task_type", "study"),
                review_questions=task.get("review_questions", []),
            )
        )

    final_day = max(days_left, max(tasks_by_day, default=0))
    return [
        DailySchedule(
            day=day,
            scheduled_date=(
                tasks_by_day[day][0].scheduled_date
                if day in tasks_by_day else (
                    now.date() + datetime.timedelta(days=day - 1)
                ).isoformat()
            ),
            tasks=tasks_by_day.get(day, []),
            checkout_question=(
                "Làm bài ôn tập đã lưu."
                if any(task.task_type == "review" for task in tasks_by_day.get(day, []))
                else f"Câu hỏi kiểm tra nhanh cho Ngày {day}?"
            ),
        )
        for day in range(1, final_day + 1)
    ]
