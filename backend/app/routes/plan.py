"""Draft planning endpoint for the deadline-study branch."""

from fastapi import APIRouter
from pydantic import BaseModel

from core.pipeline import scan_draft

router = APIRouter(prefix="/api/v1/plan", tags=["Plan"])


class DraftPlanRequest(BaseModel):
    assignment_text: str
    draft_text: str = ""


@router.post("/draft")
def scan_draft_endpoint(request: DraftPlanRequest):
    return scan_draft(request.assignment_text, request.draft_text)
