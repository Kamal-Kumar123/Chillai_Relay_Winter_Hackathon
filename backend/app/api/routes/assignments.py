"""Assignment routes."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.core.security import CurrentUser, get_current_user, require_role
from app.schemas.assignments import (
    AssignVolunteerRequest,
    AssignmentListResponse,
    AssignmentResponse,
    DisruptionReport,
    VolunteerListResponse,
    VolunteerOption,
)
from app.services import volunteers as vol_service
from app.repositories import assignments as asgn_repo

router = APIRouter(prefix="/assignments", tags=["assignments"])


@router.get("", response_model=AssignmentListResponse)
async def list_assignments(
    status: Optional[str] = Query(None),
    volunteer_id: Optional[str] = Query(None),
    user: CurrentUser = Depends(get_current_user),
):
    assignments = asgn_repo.list_assignments(
        status=status, volunteer_id=volunteer_id
    )
    return AssignmentListResponse(
        items=[AssignmentResponse(**a) for a in assignments],
        count=len(assignments),
    )


@router.get("/available-volunteers", response_model=VolunteerListResponse)
async def list_available_volunteers(
    user: CurrentUser = Depends(require_role("coordinator")),
):
    items = vol_service.list_available_volunteers()
    return VolunteerListResponse(
        items=[VolunteerOption(**v) for v in items],
        count=len(items),
    )


@router.get("/{assignment_id}", response_model=AssignmentResponse)
async def get_assignment(
    assignment_id: str,
    user: CurrentUser = Depends(get_current_user),
):
    assignment = asgn_repo.get_assignment(assignment_id)
    return AssignmentResponse(**assignment)


@router.post("/{assignment_id}/assign", response_model=AssignmentResponse)
async def assign_volunteer(
    assignment_id: str,
    body: AssignVolunteerRequest,
    user: CurrentUser = Depends(require_role("coordinator")),
):
    result = vol_service.assign_volunteer(
        assignment_id, body.volunteer_id, user.user_id
    )
    return AssignmentResponse(**result)


@router.post("/{assignment_id}/claim", response_model=AssignmentResponse)
async def claim_assignment(
    assignment_id: str,
    user: CurrentUser = Depends(require_role("volunteer")),
):
    result = vol_service.claim_assignment(assignment_id, user.user_id)
    return AssignmentResponse(**result)


@router.post("/{assignment_id}/pickup", response_model=AssignmentResponse)
async def pickup_assignment(
    assignment_id: str,
    user: CurrentUser = Depends(require_role("volunteer")),
):
    result = vol_service.pickup_assignment(assignment_id, user.user_id)
    return AssignmentResponse(**result)


@router.post("/{assignment_id}/deliver", response_model=AssignmentResponse)
async def deliver_assignment(
    assignment_id: str,
    user: CurrentUser = Depends(require_role("volunteer")),
):
    result = vol_service.deliver_assignment(assignment_id, user.user_id)
    return AssignmentResponse(**result)


@router.post("/{assignment_id}/confirm", response_model=AssignmentResponse)
async def confirm_delivery(
    assignment_id: str,
    user: CurrentUser = Depends(require_role("ngo", "coordinator")),
):
    result = vol_service.confirm_receipt(
        assignment_id,
        user.user_id,
        role=user.role,
        organisation_id=user.organisation_id,
    )
    return AssignmentResponse(**result)


@router.post("/{assignment_id}/cancel", response_model=AssignmentResponse)
async def cancel_assignment(
    assignment_id: str,
    user: CurrentUser = Depends(require_role("coordinator", "volunteer")),
):
    result = vol_service.cancel_assignment(
        assignment_id,
        user.user_id,
        role=user.role,
    )
    return AssignmentResponse(**result)


@router.post("/{assignment_id}/report-disruption", response_model=AssignmentResponse)
async def report_disruption(
    assignment_id: str,
    body: DisruptionReport,
    user: CurrentUser = Depends(require_role("volunteer")),
):
    result = vol_service.report_disruption(
        assignment_id, user.user_id, body.reason
    )
    return AssignmentResponse(**result)
