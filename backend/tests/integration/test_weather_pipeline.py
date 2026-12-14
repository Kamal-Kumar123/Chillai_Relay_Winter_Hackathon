"""Feature + pipeline tests: weather fixtures and severe scenario risk."""
from __future__ import annotations

import pytest

from app.services.weather import (
    calculate_risk,
    simulate_weather,
    get_weather,
    KASHMIR_LOCATIONS,
)


@pytest.mark.asyncio
async def test_get_weather_fixture_srinagar():
    snap = await get_weather("srinagar")
    assert snap["location_id"] == "srinagar"
    assert snap["source"] == "fixture"
    assert "risk_indicators" in snap
    assert len(snap["forecast"]) > 0


def test_simulate_severe_snowfall_raises_risk():
    snap = simulate_weather("gulmarg", "severe_snowfall")
    risk = snap["risk_indicators"]
    assert risk["overall_risk"] in ("high", "severe", "moderate")
    assert risk["risk_score"] > 0
    assert risk["total_snowfall_cm"] > 0


def test_simulate_normal_is_low_or_moderate():
    snap = simulate_weather("pahalgam", "normal")
    assert snap["risk_indicators"]["overall_risk"] in ("low", "moderate")


def test_kashmir_locations_complete():
    assert set(KASHMIR_LOCATIONS.keys()) >= {
        "srinagar", "gulmarg", "pahalgam", "anantnag", "baramulla"
    }


def test_calculate_risk_empty_forecast():
    risk = calculate_risk([])
    assert risk["overall_risk"] == "low"
    assert risk["risk_score"] == 0
