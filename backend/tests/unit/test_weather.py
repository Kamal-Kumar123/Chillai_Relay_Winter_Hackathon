"""Unit tests for weather risk calculation."""
import pytest
from app.services.weather import calculate_risk


def test_normal_weather_low_risk():
    forecast = [
        {"snowfall": 0.0, "temperature_2m": -2.0, "wind_speed_10m": 10.0}
        for _ in range(24)
    ]
    risk = calculate_risk(forecast)
    assert risk["overall_risk"] == "low"


def test_severe_snowfall_high_risk():
    forecast = [
        {"snowfall": 5.0, "temperature_2m": -12.0, "wind_speed_10m": 40.0}
        for _ in range(24)
    ]
    risk = calculate_risk(forecast)
    assert risk["overall_risk"] in ("high", "severe")


def test_empty_forecast():
    risk = calculate_risk([])
    assert risk["overall_risk"] == "low"
    assert risk["risk_score"] == 0.0


def test_mixed_conditions():
    forecast = [
        {"snowfall": 0.0, "temperature_2m": -3.0, "wind_speed_10m": 15.0},
        {"snowfall": 2.0, "temperature_2m": -8.0, "wind_speed_10m": 25.0},
        {"snowfall": 4.0, "temperature_2m": -12.0, "wind_speed_10m": 35.0},
    ]
    risk = calculate_risk(forecast)
    assert risk["overall_risk"] in ("moderate", "high", "severe")
