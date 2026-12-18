"""Analytics routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, get_current_user, require_role
from app.schemas.analytics import BenchmarkResult, FulfilmentResponse, OverviewMetrics
from app.services import analytics as analytics_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/overview", response_model=OverviewMetrics)
async def get_overview(user: CurrentUser = Depends(get_current_user)):
    # Collection centres / NGOs only see their own stock totals — not the whole network
    org_scope = None
    if user.role in ("collection_centre", "ngo"):
        org_scope = user.organisation_id
    return OverviewMetrics(**analytics_service.get_overview(organisation_id=org_scope))


@router.get("/fulfilment", response_model=FulfilmentResponse)
async def get_fulfilment(user: CurrentUser = Depends(get_current_user)):
    return FulfilmentResponse(**analytics_service.get_fulfilment())


@router.post("/benchmark", response_model=BenchmarkResult)
async def run_benchmark(
    user: CurrentUser = Depends(require_role("coordinator")),
):
    return BenchmarkResult(**analytics_service.run_benchmark())
