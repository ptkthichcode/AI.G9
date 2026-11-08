from pydantic import BaseModel
from typing import List, Optional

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