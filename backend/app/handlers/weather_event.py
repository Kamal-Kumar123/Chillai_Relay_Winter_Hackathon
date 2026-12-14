"""EventBridge weather processing Lambda handler."""
from __future__ import annotations

import asyncio
import json

from app.core.logging import logger
from app.services import weather as weather_service
from app.services import replanning as replan_service


def handler(event, context):
    logger.info(f"Weather event handler invoked: {json.dumps(event, default=str)}")
    loop = asyncio.new_event_loop()
    try:
        result = loop.run_until_complete(_process_weather())
        return {"statusCode": 200, "body": json.dumps(result, default=str)}
    except Exception as e:
        logger.error(f"Weather processing error: {e}")
        return {"statusCode": 500, "body": json.dumps({"error": str(e)})}
    finally:
        loop.close()


async def _process_weather():
    snapshots = await weather_service.refresh_all_locations()

    high_risk = [
        s for s in snapshots
        if s.get("risk_indicators", {}).get("overall_risk") in ("high", "severe")
    ]

    result = {"locations_updated": len(snapshots), "high_risk": len(high_risk)}

    if high_risk:
        proposal = replan_service.generate_replanning_proposal()
        result["replanning_proposal"] = proposal.get("proposal_id", "none")

    return result
