from backend.app.schemas import (
    FeasibilityStatus,
    DocumentSection,
    DailySchedule,
    ScheduleResponse,
    QuizItem
)
from fastapi import APIRouter, HTTPException
from backend.app.schemas import FeasibilityStatus, DocumentSection, DailySchedule
# Import hàm từ file feasibility_scheduler.py
from backend.app.services.feasibility_scheduler import evaluate_feasibility
# Import thuật toán Ma trận 4x3
from backend.app.services.matrix_4x3 import generate_matrix_schedule

router = APIRouter(prefix="/api/v1/schedule", tags=["Schedule"])

# Kiểm tra tính khả thi
@router.post("/check-feasibility", response_model=FeasibilityStatus)
def check_feasibility_api(
        sections: list[DocumentSection],
        available_hours_per_day: float,
        days_left: int
):
    return evaluate_feasibility(sections, available_hours_per_day, days_left)

# API: TẠO LỊCH HỌC THỰC TẾ
@router.post("/generate", response_model=list[DailySchedule])
def generate_actual_schedule(
        sections: list[DocumentSection],
        days_left: int
):
    return generate_matrix_schedule(sections, days_left)

# API: TỔNG HỢP TOÀN BỘ KẾT QUẢ
@router.post("/plan", response_model=ScheduleResponse)
def create_full_schedule(
        sections: list[DocumentSection],
        available_hours_per_day: float,
        days_left: int
):
    # chốt chặn an toàn:
    if days_left <= 0 or available_hours_per_day <= 0:
        raise HTTPException(status_code=400, detail="Số ngày học và thời gian mỗi ngày phải lớn hơn 0")

    # 1. Chạy thuật toán Feasibility Gate
    feasibility = evaluate_feasibility(sections, available_hours_per_day, days_left)

    # 2. Chạy thuật toán Ma trận 4x3
    schedule = generate_matrix_schedule(sections, days_left)

    # 3. Tạo Quiz giả định
    mock_quiz = [
        QuizItem(
            question_text="Kiến thức cốt lõi của chương này là gì?",
            options=["Khái niệm", "Công thức", "Ứng dụng", "Tất cả"],
            correct_answer="Tất cả"
        )
    ]

    # 4. Trả về toàn bộ dữ liệu cho Frontend
    return ScheduleResponse(
        document_sections=sections,
        diagnostic_quiz=mock_quiz,
        feasibility_status=feasibility,
        daily_schedule=schedule
    )