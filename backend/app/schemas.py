from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date, datetime

# --- Output 1: Document Parsing & Quiz ---
class DocumentSection(BaseModel):
    section_name: str
    page_count: int
    difficulty: str
    estimated_minutes: int
    deducted: bool = False
    content: str = ""
    key_points: List[str] = Field(default_factory=list)


class ReviewQuestion(BaseModel):
    id: str
    type: str
    section_id: str
    question: str
    options: Optional[List[str]] = None
    correct_answer: Optional[str] = None
    accepted_answers: Optional[List[str]] = None
    explanation: str = ""
    source: str


class ReviewDay(BaseModel):
    day: int
    scheduled_date: str
    plan_minutes: int
    questions: List[ReviewQuestion] = Field(default_factory=list)


class ReviewGradeRequest(BaseModel):
    question: ReviewQuestion
    answer: str

class QuizItem(BaseModel):
    question_text: str
    options: List[str]
    correct_answer: str

# --- Output 2: Feasibility Gate (Trạng thái khóa Mức A/A+) ---
class FeasibilityStatus(BaseModel):
    is_tier_1_locked: bool
    warning_message: Optional[str] = None
    tier_locked: dict = Field(default_factory=dict)
    tier_lock_reasons: dict = Field(default_factory=dict)

# --- Output 3 & 4: Daily Schedule & Checkout ---
class TaskItem(BaseModel):
    task_name: str
    page_reference: str
    duration_minutes: int
    scheduled_date: Optional[str] = None
    is_gray_dead_task: bool = False
    task_type: str = "study"
    review_questions: List[ReviewQuestion] = Field(default_factory=list)

class DailySchedule(BaseModel):
    day: int
    scheduled_date: Optional[str] = None
    tasks: List[TaskItem]
    checkout_question: str

class ScheduleResponse(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    document_sections: List[DocumentSection]
    diagnostic_quiz: List[QuizItem]
    feasibility_status: FeasibilityStatus
    daily_schedule: List[DailySchedule]


class PlanScheduleRequest(BaseModel):
    sections: List[dict]
    target_tier: str
    daily_minutes: int
    start_date: date
    deadline_at: datetime
    previous_schedule: List[dict] = Field(default_factory=list)
    review_questions: List[dict] = Field(default_factory=list)
    incorrect_question_ids: List[str] = Field(default_factory=list)
    review_sections: List[dict] = Field(default_factory=list)
    now: Optional[datetime] = None
    allow_past_start: bool = False


class PlanDateValidationRequest(BaseModel):
    start_date: date
    deadline_at: datetime
    now: Optional[datetime] = None


class PlanQuotaItem(BaseModel):
    id: int
    start_date: date
    deadline: date
    daily_time_budget: float
    schedule: List[dict] = Field(default_factory=list)


class PlanQuotaCheckRequest(BaseModel):
    plans: List[PlanQuotaItem] = Field(default_factory=list)
    candidate: PlanQuotaItem
    exclude_plan_id: Optional[int] = None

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