"""Document-grounded review quiz generation and deterministic grading."""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from ai.tv1_parsing_quiz.review_quiz import generate_review_questions
from core.review import grade_review_question

router = APIRouter(prefix="/api/v1/review", tags=["Review"])


class ReviewGenerateRequest(BaseModel):
    sections: list[dict[str, Any]] = Field(default_factory=list)
    count: int = Field(default=1, ge=1, le=500)


class ReviewGradeRequest(BaseModel):
    question: dict[str, Any]
    answer: str


@router.post("/generate")
def generate_review(request: ReviewGenerateRequest):
    questions = generate_review_questions(request.sections, request.count)
    return {
        "questions": questions,
        "automatic_fallback": any(
            question.get("source_kind") == "automatic" for question in questions
        ),
    }


@router.post("/grade")
def grade_review(request: ReviewGradeRequest):
    return {
        "correct": grade_review_question(request.question, request.answer),
    }
