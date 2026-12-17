"""Weather service."""
from __future__ import annotations

import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx

from app.core.config import settings
from app.core.errors import ServiceUnavailableError, ValidationError
from app.core.logging import logger
from app.repositories import weather as weather_repo


KASHMIR_LOCATIONS = {
    "srinagar": {"latitude": 34.0837, "longitude": 74.7973, "name": "Srinagar"},
    "gulmarg": {"latitude": 34.0484, "longitude": 74.3805, "name": "Gulmarg"},
    "pahalgam": {"latitude": 34.0161, "longitude": 75.3150, "name": "Pahalgam"},
    "anantnag": {"latitude": 33.7311, "longitude": 75.1487, "name": "Anantnag"},
    "baramulla": {"latitude": 34.1986, "longitude": 74.3639, "name": "Baramulla"},
}


def _load_fixture(scenario: str = "normal") -> List[Dict[str, Any]]:
    base = Path(__file__).parent.parent.parent.parent / "data" / "weather"
    fixture_file = base / f"{scenario}.json"
    if fixture_file.exists():
        with open(fixture_file) as f:
            return json.load(f)

    now = datetime.now(timezone.utc)
    hours = []
    for i in range(72):
        t = now + timedelta(hours=i)
        if scenario == "severe_snowfall":
            temp = -8.0 - (i % 12)
            snowfall = 3.5 + (i % 6) * 0.5
            wind = 35.0 + (i % 8) * 2
            precip = 85 + (i % 15)
            code = 71 if i % 3 == 0 else 73
        else:
            temp = -2.0 + (i % 12) * 0.5
            snowfall = 0.0 if i % 8 != 0 else 0.5
            wind = 10.0 + (i % 6)
            precip = 20 + (i % 20)
            code = 0 if snowfall == 0 else 71

        hours.append({
            "time": t.isoformat(),
            "temperature_2m": round(temp, 1),
            "apparent_temperature": round(temp - 5, 1),
            "snowfall": round(snowfall, 1),
            "precipitation_probability": min(precip, 100),
            "wind_speed_10m": round(wind, 1),
            "weather_code": code,
        })
    return hours


async def get_weather(location_id: str) -> Dict[str, Any]:
    existing = weather_repo.get_snapshot(location_id)
    if existing:
        expires = existing.get("expires_at", "")
        if expires:
            try:
                exp_dt = datetime.fromisoformat(expires)
                if exp_dt > datetime.now(timezone.utc):
                    return existing
            except (ValueError, TypeError):
                pass

    if settings.WEATHER_PROVIDER == "fixture":
        return _get_fixture_weather(location_id)
    else:
        return await _get_live_weather(location_id)


def _get_fixture_weather(location_id: str, scenario: str = "normal") -> Dict[str, Any]:
    loc = KASHMIR_LOCATIONS.get(location_id, KASHMIR_LOCATIONS.get("srinagar"))
    forecast = _load_fixture(scenario)
    now = datetime.now(timezone.utc)

    risk = calculate_risk(forecast)

    snapshot = {
        "location_id": location_id,
        "latitude": loc["latitude"],
        "longitude": loc["longitude"],
        "forecast": forecast,
        "source": "fixture",
        "mode": "fixture",
        "risk_indicators": risk,
        "fetched_at": now.isoformat(),
        "expires_at": (now + timedelta(minutes=settings.WEATHER_CACHE_MINUTES)).isoformat(),
    }
    weather_repo.save_snapshot(snapshot)
    return snapshot


async def _get_live_weather(location_id: str) -> Dict[str, Any]:
    loc = KASHMIR_LOCATIONS.get(location_id)
    if not loc:
        raise ValidationError(f"Unknown location: {location_id}")

    params = {
        "latitude": loc["latitude"],
        "longitude": loc["longitude"],
        "hourly": "temperature_2m,apparent_temperature,snowfall,precipitation_probability,wind_speed_10m,weather_code",
        "timezone": "Asia/Kolkata",
        "forecast_days": 3,
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(settings.WEATHER_BASE_URL, params=params)
            resp.raise_for_status()
            data = resp.json()
    except Exception as e:
        logger.error(f"Weather API error: {e}")
        return _get_fixture_weather(location_id)

    hourly = data.get("hourly", {})
    times = hourly.get("time", [])
    forecast = []
    for i, t in enumerate(times):
        forecast.append({
            "time": t,
            "temperature_2m": hourly.get("temperature_2m", [0])[i] if i < len(hourly.get("temperature_2m", [])) else 0,
            "apparent_temperature": hourly.get("apparent_temperature", [0])[i] if i < len(hourly.get("apparent_temperature", [])) else 0,
            "snowfall": hourly.get("snowfall", [0])[i] if i < len(hourly.get("snowfall", [])) else 0,
            "precipitation_probability": hourly.get("precipitation_probability", [0])[i] if i < len(hourly.get("precipitation_probability", [])) else 0,
            "wind_speed_10m": hourly.get("wind_speed_10m", [0])[i] if i < len(hourly.get("wind_speed_10m", [])) else 0,
            "weather_code": hourly.get("weather_code", [0])[i] if i < len(hourly.get("weather_code", [])) else 0,
        })

    now = datetime.now(timezone.utc)
    risk = calculate_risk(forecast)
    snapshot = {
        "location_id": location_id,
        "latitude": loc["latitude"],
        "longitude": loc["longitude"],
        "forecast": forecast,
        "source": "open_meteo",
        "mode": "live",
        "risk_indicators": risk,
        "fetched_at": now.isoformat(),
        "expires_at": (now + timedelta(minutes=settings.WEATHER_CACHE_MINUTES)).isoformat(),
    }
    weather_repo.save_snapshot(snapshot)
    return snapshot


def simulate_weather(location_id: str, scenario: str = "severe_snowfall") -> Dict[str, Any]:
    return _get_fixture_weather(location_id, scenario)


async def refresh_all_locations() -> List[Dict[str, Any]]:
    """Force-refresh every Kashmir location (bypasses cache)."""
    results = []
    for loc_id in KASHMIR_LOCATIONS:
        if settings.WEATHER_PROVIDER == "fixture":
            snapshot = _get_fixture_weather(loc_id)
        else:
            snapshot = await _get_live_weather(loc_id)
        results.append(snapshot)
    return results


def calculate_risk(forecast: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not forecast:
        return {
            "overall_risk": "low",
            "snowfall_risk": "low",
            "temperature_risk": "low",
            "wind_risk": "low",
            "risk_score": 0.0,
            "affected_hours": 0,
        }

    total_snowfall = sum(h.get("snowfall", 0) for h in forecast)
    min_temp = min(h.get("temperature_2m", 0) for h in forecast)
    max_wind = max(h.get("wind_speed_10m", 0) for h in forecast)
    heavy_hours = sum(1 for h in forecast if h.get("snowfall", 0) > 1.0)

    snow_risk = "low"
    if total_snowfall > 20:
        snow_risk = "severe"
    elif total_snowfall > 10:
        snow_risk = "high"
    elif total_snowfall > 3:
        snow_risk = "moderate"

    temp_risk = "low"
    if min_temp < -15:
        temp_risk = "severe"
    elif min_temp < -10:
        temp_risk = "high"
    elif min_temp < -5:
        temp_risk = "moderate"

    wind_risk = "low"
    if max_wind > 50:
        wind_risk = "severe"
    elif max_wind > 35:
        wind_risk = "high"
    elif max_wind > 20:
        wind_risk = "moderate"

    risk_map = {"low": 0, "moderate": 1, "high": 2, "severe": 3}
    max_risk_val = max(risk_map[snow_risk], risk_map[temp_risk], risk_map[wind_risk])
    overall = ["low", "moderate", "high", "severe"][max_risk_val]

    score = (
        risk_map[snow_risk] * 40 +
        risk_map[temp_risk] * 35 +
        risk_map[wind_risk] * 25
    ) / 3.0

    return {
        "overall_risk": overall,
        "snowfall_risk": snow_risk,
        "temperature_risk": temp_risk,
        "wind_risk": wind_risk,
        "risk_score": round(score, 1),
        "affected_hours": heavy_hours,
        "total_snowfall_cm": round(total_snowfall, 1),
        "min_temperature": round(min_temp, 1),
        "max_wind_speed": round(max_wind, 1),
    }
