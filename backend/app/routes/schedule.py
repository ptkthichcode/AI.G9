from fastapi import APIRouter
from backend.app.schemas import FeasibilityStatus, DocumentSection, DailySchedule
# Import hàm từ file feasibility_scheduler.py
from backend.app.services.feasibility_scheduler import evaluate_feasibility
# Import thuật toán Ma trận 4x3
from backend.app.services.matrix_4x3 import generate_matrix_schedule

router = APIRouter(prefix="/api/v1/schedule", tags=["Schedule"])

@router.post("/check-feasibility", response_model=FeasibilityStatus)
def check_feasibility_api(
        sections: list[DocumentSection],
        available_hours_per_day: float,
        days_left: int
):
    return evaluate_feasibility(sections, available_hours_per_day, days_left)

# --- API MỚI: TẠO LỊCH HỌC THỰC TẾ ---
@router.post("/generate", response_model=list[DailySchedule])
def generate_actual_schedule(
        sections: list[DocumentSection],
        days_left: int
):
    return generate_matrix_schedule(sections, days_left)