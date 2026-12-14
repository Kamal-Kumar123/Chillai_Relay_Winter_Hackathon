"""Replanning routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, get_current_user, require_role
from app.schemas.weather import ReplanningListResponse, ReplanningProposalResponse
from app.services import replanning as replan_service

router = APIRouter(prefix="/replanning", tags=["replanning"])


@router.post("/generate")
async def generate_replanning(
    user: CurrentUser = Depends(require_role("coordinator")),
):
    return replan_service.generate_replanning_proposal()


@router.get("")
async def list_proposals(
    user: CurrentUser = Depends(get_current_user),
):
    proposals = replan_service.list_proposals()
    return ReplanningListResponse(
        items=[ReplanningProposalResponse(**p) for p in proposals],
        count=len(proposals),
    )


@router.get("/{proposal_id}")
async def get_proposal(
    proposal_id: str,
    user: CurrentUser = Depends(get_current_user),
):
    return replan_service.get_proposal(proposal_id)


@router.post("/{proposal_id}/approve")
async def approve_proposal(
    proposal_id: str,
    user: CurrentUser = Depends(require_role("coordinator")),
):
    return replan_service.approve_proposal(proposal_id, user.user_id)


@router.post("/{proposal_id}/reject")
async def reject_proposal(
    proposal_id: str,
    user: CurrentUser = Depends(require_role("coordinator")),
):
    return replan_service.reject_proposal(proposal_id, user.user_id)
