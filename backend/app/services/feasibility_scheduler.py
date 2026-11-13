from typing import List
# Đảm bảo import đúng từ file schemas.py ở thư mục app
from backend.app.schemas import DocumentSection, FeasibilityStatus

# Hệ số nhân thời gian dựa trên độ khó của tài liệu
DIFFICULTY_WEIGHTS = {
    "Dễ": 1.0,
    "Trung bình": 1.3,
    "Khó": 1.8
}

def evaluate_feasibility(
        sections: List[DocumentSection],
        available_hours_per_day: float,
        days_left: int
) -> FeasibilityStatus:
    """
    Tính thời gian tối thiểu T_min và so sánh với tổng quỹ thời gian T_avail.
    Nếu T_min > T_avail -> Khóa Mức A/A+ (is_tier_1_locked = True)
    """
    # Tính T_min (tổng thời gian tối thiểu cần thiết, có nhân hệ số độ khó)
    total_min_minutes = 0.0
    for sec in sections:
        weight = DIFFICULTY_WEIGHTS.get(sec.difficulty, 1.0)
        total_min_minutes += sec.estimated_minutes * weight

    # Tính T_avail (tổng quỹ thời gian thực tế người dùng có)
    total_available_minutes = available_hours_per_day * 60 * days_left

    # So sánh và trả về kết quả cho Frontend
    if total_min_minutes > total_available_minutes:
        return FeasibilityStatus(
            is_tier_1_locked=True,
            warning_message=f"Tải nhận thức quá lớn ({int(total_min_minutes)} phút cần thiết so với {int(total_available_minutes)} phút hiện có). Đã khóa mục tiêu Mức A/A+."
        )

    return FeasibilityStatus(
        is_tier_1_locked=False,
        warning_message="Quỹ thời gian khả thi cho mục tiêu Mức A/A+."
    )