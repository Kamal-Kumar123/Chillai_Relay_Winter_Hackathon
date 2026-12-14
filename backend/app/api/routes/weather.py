"""Weather routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.config import settings
from app.core.security import CurrentUser, get_current_user, require_role
from app.schemas.weather import WeatherSimulateRequest, WeatherSnapshot
from app.services import weather as weather_service

router = APIRouter(prefix="/weather", tags=["weather"])


@router.get("/{location_id}")
async def get_weather(
    location_id: str,
    user: CurrentUser = Depends(get_current_user),
):
    return await weather_service.get_weather(location_id)


@router.post("/refresh")
async def refresh_weather(
    user: CurrentUser = Depends(require_role("coordinator")),
):
    return await weather_service.refresh_all_locations()


@router.post("/simulate")
async def simulate_weather(
    body: WeatherSimulateRequest,
    user: CurrentUser = Depends(require_role("coordinator")),
):
    if not settings.DEMO_MODE and settings.is_production:
        from app.core.errors import ForbiddenError
        raise ForbiddenError("Weather simulation only available in demo mode.")
    return weather_service.simulate_weather(body.location_id, body.scenario)
