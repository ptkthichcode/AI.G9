from fastapi import APIRouter
from backend.app.schemas import FeasibilityStatus, DocumentSection
# Import hàm từ file feasibility_scheduler.py bạn vừa viết
from backend.app.services.feasibility_scheduler import evaluate_feasibility

router = APIRouter(prefix="/api/v1/schedule", tags=["Schedule"])

@router.post("/check-feasibility", response_model=FeasibilityStatus)
def check_feasibility_api(
        sections: list[DocumentSection],
        available_hours_per_day: float,
        days_left: int
):
    return evaluate_feasibility(sections, available_hours_per_day, days_left)