"""Health check routes."""
from __future__ import annotations

from fastapi import APIRouter

from app.core.config import settings
from app.repositories.dynamodb import check_dynamodb_health
from app.schemas.common import DependencyHealth, HealthDependenciesResponse, HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="healthy",
        app_name=settings.APP_NAME,
        environment=settings.APP_ENV,
        llm_provider=settings.LLM_PROVIDER,
        llm_model=settings.LLM_MODEL,
        weather_provider=settings.WEATHER_PROVIDER,
        allow_cloud_llm=settings.ALLOW_CLOUD_LLM,
        auth_provider=settings.AUTH_PROVIDER,
    )


@router.get("/health/dependencies", response_model=HealthDependenciesResponse)
async def health_dependencies():
    deps = []

    db_health = await check_dynamodb_health()
    deps.append(DependencyHealth(
        name="dynamodb",
        status=db_health["status"],
        latency_ms=db_health.get("latency_ms"),
        message=db_health.get("message"),
    ))

    try:
        from app.ai.factory import get_llm_provider
        provider = get_llm_provider()
        ai_health = await provider.health_check()
        deps.append(DependencyHealth(
            name="llm",
            status=ai_health.get("status", "unknown"),
            latency_ms=ai_health.get("latency_ms"),
            message=ai_health.get("message"),
        ))
    except Exception as e:
        deps.append(DependencyHealth(
            name="llm", status="unhealthy", message=str(e)
        ))

    overall = "healthy" if all(d.status == "healthy" for d in deps) else "degraded"
    return HealthDependenciesResponse(status=overall, dependencies=deps)
