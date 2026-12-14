"""Weather schemas."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class WeatherForecastHour(BaseModel):
    time: str
    temperature_2m: float
    apparent_temperature: float
    snowfall: float
    precipitation_probability: int
    wind_speed_10m: float
    weather_code: int


class RiskIndicators(BaseModel):
    overall_risk: str = "low"  # low, moderate, high, severe
    snowfall_risk: str = "low"
    temperature_risk: str = "low"
    wind_risk: str = "low"
    risk_score: float = 0.0
    affected_hours: int = 0


class WeatherSnapshot(BaseModel):
    location_id: str
    latitude: float
    longitude: float
    forecast: List[WeatherForecastHour] = []
    source: str = "fixture"
    mode: str = "fixture"
    risk_indicators: Optional[Dict[str, Any]] = None
    fetched_at: str = ""
    expires_at: str = ""


class WeatherSimulateRequest(BaseModel):
    location_id: str
    scenario: str = "severe_snowfall"


class ReplanningProposalResponse(BaseModel):
    proposal_id: str
    affected_plan_ids: List[str] = []
    affected_assignment_ids: List[str] = []
    original_versions: Dict[str, int] = {}
    previous_plan: Optional[Dict[str, Any]] = None
    proposed_plan: Optional[Dict[str, Any]] = None
    weather_snapshot_id: Optional[str] = None
    reason: str = ""
    status: str = "pending"
    created_at: str = ""
    approved_by: Optional[str] = None


class ReplanningListResponse(BaseModel):
    items: List[ReplanningProposalResponse]
    count: int
