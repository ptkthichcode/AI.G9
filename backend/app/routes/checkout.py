"""AI1/AI2 checkout endpoints without MongoDB dependencies."""

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from core.pipeline import checkout_generate, checkout_grade

router = APIRouter(prefix="/api/v1/checkout", tags=["Checkout"])


class CheckoutRequest(BaseModel):
    branch: str
    stage: str
    payload: dict[str, Any] = Field(default_factory=dict)


@router.post("")
def checkout_endpoint(request: CheckoutRequest):
    branch = request.branch.strip().upper()
    stage = request.stage.strip().lower()
    if branch not in {"A", "B"} or stage not in {"generate", "grade"}:
        raise HTTPException(
            status_code=400,
            detail="branch phải là A/B và stage phải là generate/grade.",
        )
    service = checkout_generate if stage == "generate" else checkout_grade
    result = service(branch, **request.payload)
    if result.get("error"):
        raise HTTPException(status_code=422, detail=result["error"])
    return result