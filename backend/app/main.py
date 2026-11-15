from fastapi import FastAPI
# Import các router từ thư mục routes
from backend.app.routes import schedule, quiz, auth
from backend.app.routes import chat
from fastapi.middleware.cors import CORSMiddleware
from backend.app.schemas import (
    DocumentSection, QuizItem, FeasibilityStatus,
    TaskItem, DailySchedule, ScheduleResponse
)

app = FastAPI(
    title="Hệ thống Lập lịch Thích ứng - Nhóm 9",
    description="Backend API hỗ trợ Adaptive Quiz và Lập lịch học tập"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Trong thực tế sẽ thay bằng domain của frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Đăng ký các Router vào ứng dụng
app.include_router(schedule.router, tags=["Schedule"])
app.include_router(quiz.router, prefix="/quiz", tags=["Quiz & Database"])
app.include_router(chat.router, prefix="/chat", tags=["Chat"])
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])

@app.get("/")
async def root():
    return {"message": "API Backend đang hoạt động bình thường"}

@app.post("/api/v1/generate-schedule", response_model=ScheduleResponse, tags=["Schedule"])
def generate_mock_schedule():
    """
    Endpoint trả về dữ liệu giả lập (Mock Data) theo chuẩn JSON Schema.
    Dùng cho Tuần 1. Tuần 2 sẽ được thay thế bằng thuật toán thật.
    """
    return {
        "document_sections": [
            {"section_name": "Phần 1: Perceptron", "page_count": 5, "difficulty": "Dễ", "estimated_minutes": 30},
            {"section_name": "Phần 2: Backpropagation", "page_count": 10, "difficulty": "Khó", "estimated_minutes": 90}
        ],
        "diagnostic_quiz": [
            {
                "question_text": "Perceptron là gì?",
                "options": ["A. Hàm mất mát", "B. Cổng logic", "C. Nơ-ron nhân tạo", "D. Thuật toán"],
                "correct_answer": "C"
            }
        ],
        "feasibility_status": {
            "is_tier_1_locked": True,
            "warning_message": "Quỹ thời gian không đủ, vượt tải nhận thức"
        },
        "daily_schedule": [
            {
                "day": 1,
                "tasks": [
                    {"task_name": "Đọc Phần 1", "page_reference": "Trang 1-5", "duration_minutes": 30, "is_gray_dead_task": False}
                ],
                "checkout_question": "Khái niệm cốt lõi của phần 1 là gì?"
            }
        ]
    }