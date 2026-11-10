from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

# --- Output 1: Document Parsing & Quiz ---
class DocumentSection(BaseModel):
    section_name: str
    page_count: int
    difficulty: str
    estimated_minutes: int

class QuizItem(BaseModel):
    question_text: str
    options: List[str]
    correct_answer: str

# --- Output 2: Feasibility Gate (Trạng thái khóa Mức A/A+) ---
class FeasibilityStatus(BaseModel):
    is_tier_1_locked: bool
    warning_message: Optional[str] = None

# --- Output 3 & 4: Daily Schedule & Checkout ---
class TaskItem(BaseModel):
    task_name: str
    page_reference: str
    duration_minutes: int
    is_gray_dead_task: bool = False

class DailySchedule(BaseModel):
    day: int
    tasks: List[TaskItem]
    checkout_question: str

class ScheduleResponse(BaseModel):
    document_sections: List[DocumentSection]
    diagnostic_quiz: List[QuizItem]
    feasibility_status: FeasibilityStatus
    daily_schedule: List[DailySchedule]

# MODELS CHO DATABASE (MONGODB)
class Option(BaseModel):
    key: str          # Ví dụ: "A", "B", "C", "D"
    text: str         # Nội dung đáp án

class Question(BaseModel):
    question_id: str
    content: str
    options: List[Option]
    correct_answer: str
    user_answer: Optional[str] = None
    is_correct: Optional[bool] = None

class QuizSessionCreate(BaseModel):
    user_id: str
    topic: str
    total_questions: int = 5

class QuizSessionInDB(BaseModel):
    user_id: str
    topic: str
    questions: List[Question] = []
    status: str = "in_progress"
    score: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ChatMessage(BaseModel):
    sender: str       # "user" hoặc "assistant"
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ChatSessionInDB(BaseModel):
    user_id: str
    session_id: str
    messages: List[ChatMessage] = []