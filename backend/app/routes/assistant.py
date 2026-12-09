"""In-document assistant endpoint that does not require MongoDB."""

from typing import Any, Optional

from fastapi import APIRouter
from pydantic import BaseModel, Field

from core.pipeline import ask_assistant

router = APIRouter(prefix="/api/v1/assistant", tags=["Assistant"])


class AssistantRequest(BaseModel):
    question: str
    sections: list[dict[str, Any]] = Field(default_factory=list)
    assignment_text: Optional[str] = None
    history: Optional[list[dict[str, Any]]] = None


@router.post("/ask")
def ask_assistant_endpoint(request: AssistantRequest):
    if request.history:
        return ask_assistant(
            request.question,
            request.sections,
            assignment_text=request.assignment_text,
            history=request.history,
        )
    return ask_assistant(
        request.question,
        request.sections,
        assignment_text=request.assignment_text,
    )
