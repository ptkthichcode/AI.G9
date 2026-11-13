from typing import List
import math
from backend.app.schemas import DocumentSection, TaskItem, DailySchedule

POMODORO_MINUTES = 25

def generate_matrix_schedule(
        sections: List[DocumentSection],
        days_left: int
) -> List[DailySchedule]:
    """
    Cắt nhỏ thời lượng tài liệu thành các block Pomodoro và phân bổ vào các ngày.
    """
    all_tasks = []

    # 1. Phân rã bài đọc thành các task nhỏ (Pomodoro 25 phút)
    for sec in sections:
        num_blocks = math.ceil(sec.estimated_minutes / POMODORO_MINUTES)
        pages_per_block = max(1, sec.page_count // num_blocks)

        for i in range(num_blocks):
            start_page = i * pages_per_block + 1
            end_page = min((i + 1) * pages_per_block, sec.page_count)

            task = TaskItem(
                task_name=f"Đọc {sec.section_name} (Phần {i+1}/{num_blocks})",
                page_reference=f"Trang {start_page}-{end_page}",
                duration_minutes=POMODORO_MINUTES,
                is_gray_dead_task=False
            )
            all_tasks.append(task)

    # 2. Rải đều các task vào số ngày (days_left)
    schedule = []
    tasks_per_day = math.ceil(len(all_tasks) / days_left) if days_left > 0 else len(all_tasks)

    for day in range(1, days_left + 1):
        start_idx = (day - 1) * tasks_per_day
        end_idx = start_idx + tasks_per_day
        daily_tasks = all_tasks[start_idx:end_idx]

        schedule.append(DailySchedule(
            day=day,
            tasks=daily_tasks,
            checkout_question=f"Câu hỏi kiểm tra nhanh cho Ngày {day}?"
        ))

    return schedule