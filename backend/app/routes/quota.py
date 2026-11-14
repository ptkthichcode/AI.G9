"""Stateless multi-plan daily quota validation."""

from fastapi import APIRouter

from backend.app.schemas import PlanQuotaCheckRequest
from core.plans import max_quota_for, quota_error_for

router = APIRouter(prefix="/api/v1/plan", tags=["Plan"])


@router.post("/quota-check")
def quota_check(request: PlanQuotaCheckRequest):
    plans = [item.model_dump() for item in request.plans]
    candidate = request.candidate.model_dump()
    candidate_id = request.exclude_plan_id or candidate["id"]
    error = quota_error_for(
        plans,
        candidate["start_date"],
        candidate["deadline"],
        float(candidate["daily_time_budget"]) * 60,
        exclude_plan_id=candidate_id,
    )
    return {
        "allowed": not bool(error),
        "error": error,
        "max_quota": max_quota_for(
            plans,
            candidate["start_date"],
            candidate["deadline"],
            exclude_plan_id=candidate_id,
        ),
    }
