from typing import List
from backend.app.schemas import DocumentSection, FeasibilityStatus
from core.feasibility import evaluate_feasibility_minutes

def evaluate_feasibility(
        sections: List[DocumentSection],
        available_hours_per_day: float,
        days_left: int
) -> FeasibilityStatus:
    """
    Tính thời gian tối thiểu T_min và so sánh với tổng quỹ thời gian T_avail.
    Nếu T_min > T_avail -> Khóa Mức A/A+ (is_tier_1_locked = True)
    """
    if days_left <= 0 or available_hours_per_day < 0:
        raise ValueError("Số ngày và quỹ thời gian không hợp lệ.")
    total_minutes = sum(
        max(0, int(section.estimated_minutes))
        for section in sections
        if not section.deducted
    )
    feasibility = evaluate_feasibility_minutes(
        total_minutes,
        int(available_hours_per_day * 60 + 0.5),
        days_left,
    )
    if feasibility["is_tier_1_locked"]:
        return FeasibilityStatus(
            is_tier_1_locked=True,
            warning_message=(
                f"Tải học tập quá lớn ({feasibility['remaining_required_minutes']} phút cần thiết "
                f"so với {feasibility['user_available_minutes']} phút hiện có). "
                "Đã khóa mục tiêu Mức A/A+."
            ),
            tier_locked=feasibility["tier_locked"],
            tier_lock_reasons=feasibility["tier_lock_reasons"],
        )

    return FeasibilityStatus(
        is_tier_1_locked=False,
        warning_message="Quỹ thời gian khả thi cho mục tiêu Mức A/A+.",
        tier_locked=feasibility["tier_locked"],
        tier_lock_reasons=feasibility["tier_lock_reasons"],
    )