"""Allocation routes."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Header

from app.core.security import CurrentUser, get_current_user, require_role
from app.schemas.allocation import (
    AllocationPlanListResponse,
    AllocationPlanResponse,
    GenerateAllocationRequest,
)
from app.services import allocation as alloc_service
from app.services import reservation as res_service
from app.ai.explanation import generate_explanation

router = APIRouter(prefix="/allocations", tags=["allocations"])


@router.post("/generate", response_model=AllocationPlanResponse, status_code=201)
async def generate_allocation(
    body: GenerateAllocationRequest,
    user: CurrentUser = Depends(require_role("coordinator")),
):
    plan = alloc_service.generate_allocation(
        request_ids=body.request_ids,
        algorithm=body.algorithm,
        actor_id=user.user_id,
    )
    return AllocationPlanResponse(**plan)


@router.get("", response_model=AllocationPlanListResponse)
async def list_allocations(
    status: Optional[str] = None,
    user: CurrentUser = Depends(get_current_user),
):
    plans = alloc_service.list_plans(status=status)
    return AllocationPlanListResponse(
        items=[AllocationPlanResponse(**p) for p in plans],
        count=len(plans),
    )


@router.get("/{plan_id}", response_model=AllocationPlanResponse)
async def get_allocation(
    plan_id: str,
    user: CurrentUser = Depends(get_current_user),
):
    plan = alloc_service.get_plan(plan_id)
    return AllocationPlanResponse(**plan)


@router.post("/{plan_id}/approve")
async def approve_allocation(
    plan_id: str,
    user: CurrentUser = Depends(require_role("coordinator")),
    x_idempotency_key: Optional[str] = Header(None),
):
    result = res_service.approve_allocation(
        plan_id=plan_id,
        actor_id=user.user_id,
        idempotency_key=x_idempotency_key,
    )
    return result


@router.post("/{plan_id}/reject")
async def reject_allocation(
    plan_id: str,
    user: CurrentUser = Depends(require_role("coordinator")),
):
    return alloc_service.reject_plan(plan_id, user.user_id)


@router.post("/{plan_id}/explain")
async def explain_allocation(
    plan_id: str,
    user: CurrentUser = Depends(get_current_user),
):
    plan = alloc_service.get_plan(plan_id)
    explanation = await generate_explanation(plan)
    return explanation
