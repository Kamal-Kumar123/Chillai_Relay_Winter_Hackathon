"""FastAPI application entry point."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.errors import AppError, app_error_handler, generic_error_handler
from app.core.logging import logger, setup_logging
from app.repositories.dynamodb import create_tables

from app.api.routes.health import router as health_router
from app.api.routes.auth import router as auth_router
from app.api.routes.inventory import router as inventory_router
from app.api.routes.requests import router as requests_router
from app.api.routes.kits import router as kits_router
from app.api.routes.allocations import router as allocations_router
from app.api.routes.assignments import router as assignments_router
from app.api.routes.weather import router as weather_router
from app.api.routes.replanning import router as replanning_router
from app.api.routes.knowledge import router as knowledge_router
from app.api.routes.ai import router as ai_router
from app.api.routes.notifications import router as notifications_router
from app.api.routes.analytics import router as analytics_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging(settings.APP_DEBUG)
    logger.info(f"Starting {settings.APP_NAME} ({settings.APP_ENV})")

    if settings.is_production:
        settings.validate_production()

    try:
        create_tables()
        logger.info("DynamoDB tables ready")
        from app.services.org_seed import ensure_default_organisations
        ensure_default_organisations()
    except Exception as e:
        logger.error(f"DynamoDB init error: {e}")

    yield
    logger.info("Shutting down")


app = FastAPI(
    title=settings.APP_NAME,
    description="Intelligent Winter Relief Orchestration System",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.APP_DEBUG else None,
    redoc_url="/redoc" if settings.APP_DEBUG else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(AppError, app_error_handler)
app.add_exception_handler(Exception, generic_error_handler)

api_prefix = settings.API_PREFIX

app.include_router(health_router, prefix=api_prefix)
app.include_router(auth_router, prefix=api_prefix)
app.include_router(inventory_router, prefix=api_prefix)
app.include_router(requests_router, prefix=api_prefix)
app.include_router(kits_router, prefix=api_prefix)
app.include_router(allocations_router, prefix=api_prefix)
app.include_router(assignments_router, prefix=api_prefix)
app.include_router(weather_router, prefix=api_prefix)
app.include_router(replanning_router, prefix=api_prefix)
app.include_router(knowledge_router, prefix=api_prefix)
app.include_router(ai_router, prefix=api_prefix)
app.include_router(notifications_router, prefix=api_prefix)
app.include_router(analytics_router, prefix=api_prefix)
