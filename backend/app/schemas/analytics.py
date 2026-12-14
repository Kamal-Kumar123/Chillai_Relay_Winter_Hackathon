"""Analytics schemas."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class OverviewMetrics(BaseModel):
    total_accepted_donations: int = 0
    available_resources: int = 0
    reserved_resources: int = 0
    dispatched_resources: int = 0
    delivered_resources: int = 0
    complete_kits_allocated: int = 0
    complete_kits_delivered: int = 0
    standalone_needs_fulfilled: int = 0
    remaining_shortages: int = 0
    demand_fulfilment_pct: float = 0.0
    priority_weighted_fulfilment: float = 0.0
    inventory_utilisation_pct: float = 0.0
    pending_deliveries: int = 0
    confirmed_deliveries: int = 0
    prevented_conflicts: int = 0
    weather_replanning_events: int = 0


class FulfilmentByCategory(BaseModel):
    category: str
    requested: int = 0
    allocated: int = 0
    delivered: int = 0


class FulfilmentResponse(BaseModel):
    by_category: List[FulfilmentByCategory] = []
    by_organisation: List[Dict[str, Any]] = []


class BenchmarkResult(BaseModel):
    greedy: Dict[str, Any] = {}
    cp_sat: Dict[str, Any] = {}
    comparison: Dict[str, Any] = {}
