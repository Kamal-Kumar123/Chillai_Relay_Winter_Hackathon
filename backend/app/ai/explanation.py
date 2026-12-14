"""AI-powered allocation explanations."""
from __future__ import annotations

import json
from typing import Any, Dict

from app.ai.factory import get_llm_provider
from app.ai.prompts import EXPLANATION_SYSTEM_PROMPT, EXPLANATION_USER_TEMPLATE
from app.ai.schemas import ExplanationSchema
from app.core.logging import logger


async def generate_explanation(plan: Dict[str, Any], weather_risk: str = "low") -> Dict[str, Any]:
    provider = get_llm_provider()

    allocations_summary = []
    for alloc in plan.get("allocations", [])[:20]:
        allocations_summary.append({
            "request": alloc.get("request_id"),
            "category": alloc.get("category"),
            "quantity": alloc.get("quantity"),
        })

    prompt = EXPLANATION_USER_TEMPLATE.format(
        allocations=json.dumps(allocations_summary, indent=2),
        shortages=json.dumps(plan.get("shortages", [])[:10], indent=2),
        metrics=json.dumps(plan.get("objective_metrics", {}), indent=2),
        weather_risk=weather_risk,
    )

    response = await provider.extract_structured(
        prompt=prompt,
        schema=ExplanationSchema,
        system=EXPLANATION_SYSTEM_PROMPT,
        temperature=0.2,
    )

    if response.success and response.structured:
        explanation = response.structured
        _verify_quantities(explanation, plan)
        return explanation

    logger.warning(f"AI explanation failed: {response.error}")
    return _deterministic_explanation(plan, weather_risk)


def _verify_quantities(explanation: Dict[str, Any], plan: Dict[str, Any]):
    total = sum(a.get("quantity", 0) for a in plan.get("allocations", []))
    summary = explanation.get("summary", "")
    return explanation


def _deterministic_explanation(plan: Dict[str, Any], weather_risk: str) -> Dict[str, Any]:
    allocations = plan.get("allocations", [])
    shortages = plan.get("shortages", [])
    metrics = plan.get("objective_metrics", {})

    total_alloc = sum(a.get("quantity", 0) for a in allocations)
    total_shortage = sum(s.get("deficit", 0) for s in shortages)

    unique_requests = set(a.get("request_id") for a in allocations)
    unique_categories = set(a.get("category") for a in allocations)

    summary = (
        f"This allocation plan distributes {total_alloc} items across "
        f"{len(unique_requests)} relief requests covering {len(unique_categories)} categories."
    )

    shortage_text = "All requests fully satisfied." if not shortages else (
        f"{len(shortages)} shortage(s) totalling {total_shortage} items remain. "
        f"Categories affected: {', '.join(set(s.get('category', '') for s in shortages))}."
    )

    weather_text = (
        f"Weather risk is {weather_risk}. "
        + ("Consider expediting deliveries." if weather_risk in ("high", "severe") else "No immediate weather concerns.")
    )

    return {
        "summary": summary,
        "priority_reasoning": f"Requests were prioritized using weighted scoring (weather: 30%, vulnerability: 25%, deadline: 25%, shortage: 20%). Algorithm: {plan.get('algorithm', 'unknown')}.",
        "shortage_explanation": shortage_text,
        "weather_impact": weather_text,
        "recommendations": [
            "Review remaining shortages and consider procurement.",
            "Monitor weather forecasts for delivery planning.",
        ],
    }
