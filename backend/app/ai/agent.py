"""Agentic AI orchestration using Strands Agents SDK (or fallback)."""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from app.ai.factory import get_llm_provider
from app.ai.prompts import ORCHESTRATION_SYSTEM_PROMPT
from app.ai.tools import AVAILABLE_TOOLS, execute_tool
from app.core.config import settings
from app.core.logging import logger


class ReliefOrchestrationAgent:
    def __init__(self):
        self.max_tool_calls = settings.AGENT_MAX_TOOL_CALLS
        self.provider = None

    async def orchestrate(self, query: str) -> Dict[str, Any]:
        self.provider = get_llm_provider()
        tool_calls_made = 0
        context_data = {}
        tool_log = []

        relevant_tools = self._select_tools(query)

        for tool_name in relevant_tools:
            if tool_calls_made >= self.max_tool_calls:
                break
            try:
                result = await execute_tool(tool_name)
                context_data[tool_name] = result
                tool_log.append({"tool": tool_name, "status": "success"})
                tool_calls_made += 1
            except Exception as e:
                tool_log.append({"tool": tool_name, "status": "error", "error": str(e)})
                logger.warning(f"Agent tool {tool_name} failed: {e}")

        response_prompt = (
            f"{ORCHESTRATION_SYSTEM_PROMPT}\n\n"
            f"User query: {query}\n\n"
            f"Data gathered:\n{json.dumps(context_data, indent=2, default=str)}\n\n"
            f"Provide a helpful operational response."
        )

        llm_response = await self.provider.generate(
            prompt=response_prompt,
            temperature=0.2,
            max_tokens=1024,
        )

        return {
            "response": llm_response.text if llm_response.success else "Unable to generate response.",
            "tools_used": tool_log,
            "tool_calls": tool_calls_made,
            "success": llm_response.success,
        }

    def _select_tools(self, query: str) -> List[str]:
        query_lower = query.lower()
        tools = []

        if any(w in query_lower for w in ["inventory", "stock", "supply", "available"]):
            tools.append("get_available_inventory")
        if any(w in query_lower for w in ["request", "need", "demand", "requirement"]):
            tools.append("get_confirmed_requests")
        if any(w in query_lower for w in ["weather", "snow", "temperature", "forecast"]):
            tools.append("get_weather_snapshot")
        if any(w in query_lower for w in ["priority", "urgent", "critical"]):
            tools.append("calculate_request_priority")
        if any(w in query_lower for w in ["allocat", "plan", "distribut", "assign"]):
            tools.extend(["get_available_inventory", "get_confirmed_requests"])
        if any(w in query_lower for w in ["risk", "danger", "hazard"]):
            tools.append("identify_at_risk_assignments")
        if any(w in query_lower for w in ["guide", "guidance", "policy", "protocol"]):
            tools.append("retrieve_relief_guidance")

        if not tools:
            tools = ["get_available_inventory", "get_confirmed_requests"]

        return list(dict.fromkeys(tools))[:self.max_tool_calls]
