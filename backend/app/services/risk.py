"""Risk assessment and priority scoring."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional


PRIORITY_WEIGHTS = {
    "weather_severity": 0.30,
    "vulnerability": 0.25,
    "deadline_urgency": 0.25,
    "shortage_severity": 0.20,
}


def calculate_priority_score(
    weather_severity: float = 0.0,
    vulnerability: float = 0.0,
    deadline_urgency: float = 0.0,
    shortage_severity: float = 0.0,
) -> Dict[str, Any]:
    weather_norm = min(max(weather_severity, 0), 100)
    vuln_norm = min(max(vulnerability, 0), 100)
    deadline_norm = min(max(deadline_urgency, 0), 100)
    shortage_norm = min(max(shortage_severity, 0), 100)

    score = (
        PRIORITY_WEIGHTS["weather_severity"] * weather_norm +
        PRIORITY_WEIGHTS["vulnerability"] * vuln_norm +
        PRIORITY_WEIGHTS["deadline_urgency"] * deadline_norm +
        PRIORITY_WEIGHTS["shortage_severity"] * shortage_norm
    )

    return {
        "priority_score": round(score, 2),
        "factors": {
            "weather_severity": round(weather_norm, 2),
            "vulnerability": round(vuln_norm, 2),
            "deadline_urgency": round(deadline_norm, 2),
            "shortage_severity": round(shortage_norm, 2),
        },
        "weights": PRIORITY_WEIGHTS,
    }


def assess_vulnerability(beneficiary_group: str) -> float:
    scores = {
        "elderly": 85.0,
        "child": 75.0,
        "adult": 40.0,
        "any": 50.0,
    }
    return scores.get(beneficiary_group, 50.0)


def assess_deadline_urgency(deadline: Optional[str]) -> float:
    if not deadline:
        return 30.0
    try:
        dl = datetime.fromisoformat(deadline)
        now = datetime.now(timezone.utc)
        hours_remaining = (dl - now).total_seconds() / 3600
        if hours_remaining <= 0:
            return 100.0
        elif hours_remaining <= 12:
            return 90.0
        elif hours_remaining <= 24:
            return 70.0
        elif hours_remaining <= 48:
            return 50.0
        elif hours_remaining <= 72:
            return 30.0
        return 15.0
    except (ValueError, TypeError):
        return 30.0


def assess_shortage_severity(requested: int, available: int) -> float:
    if requested <= 0:
        return 0.0
    if available <= 0:
        return 100.0
    ratio = available / requested
    if ratio >= 1.0:
        return 10.0
    elif ratio >= 0.75:
        return 30.0
    elif ratio >= 0.5:
        return 50.0
    elif ratio >= 0.25:
        return 75.0
    return 90.0
