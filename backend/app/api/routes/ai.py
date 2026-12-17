"""AI orchestration routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.security import CurrentUser, get_current_user, require_role
from app.ai.agent import ReliefOrchestrationAgent
from app.ai.explanation import generate_explanation

router = APIRouter(prefix="/ai", tags=["ai"])


class OrchestrateRequest(BaseModel):
    query: str


class ExplainRequest(BaseModel):
    plan_id: str


@router.post("/orchestrate")
async def orchestrate(
    body: OrchestrateRequest,
    user: CurrentUser = Depends(require_role("coordinator")),
):
    agent = ReliefOrchestrationAgent()
    return await agent.orchestrate(body.query)


@router.post("/explain")
async def explain(
    body: ExplainRequest,
    user: CurrentUser = Depends(get_current_user),
):
    from app.services.allocation import get_plan
    from app.services import weather as weather_service

    plan = get_plan(body.plan_id)
    weather_risk = "low"
    try:
        snap = await weather_service.get_weather("srinagar")
        weather_risk = (snap.get("risk_indicators") or {}).get("overall_risk") or "low"
    except Exception:
        pass
    return await generate_explanation(plan, weather_risk=weather_risk)
