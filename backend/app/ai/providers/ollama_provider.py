"""Ollama LLM provider."""
from __future__ import annotations

import json
import time
from typing import Any, Dict, Optional, Type

import httpx
from pydantic import BaseModel

from app.ai.base import BaseLLMProvider, LLMResponse
from app.core.config import settings
from app.core.logging import logger


class OllamaProvider(BaseLLMProvider):
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.LLM_MODEL
        self.temperature = settings.LLM_TEMPERATURE
        self.num_ctx = settings.LLM_CONTEXT_LENGTH
        self.max_tokens = settings.LLM_MAX_OUTPUT_TOKENS
        self.timeout = settings.LLM_TIMEOUT_SECONDS

    async def generate(self, prompt: str, **kwargs) -> LLMResponse:
        start = time.time()
        try:
            system = kwargs.get("system", "")
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": kwargs.get("temperature", self.temperature),
                    "num_ctx": self.num_ctx,
                    "num_predict": kwargs.get("max_tokens", self.max_tokens),
                },
            }
            if system:
                payload["system"] = system

            # Disable thinking mode for straightforward tasks
            if kwargs.get("think") is False or not kwargs.get("think", False):
                payload["think"] = False

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()

            latency = (time.time() - start) * 1000
            return LLMResponse(
                text=data.get("response", ""),
                model=self.model,
                provider="ollama",
                tokens_used=data.get("eval_count", 0),
                latency_ms=round(latency, 2),
                success=True,
            )
        except Exception as e:
            latency = (time.time() - start) * 1000
            logger.error(f"Ollama generate error: {e}")
            return LLMResponse(
                text="",
                model=self.model,
                provider="ollama",
                latency_ms=round(latency, 2),
                success=False,
                error=str(e),
            )

    async def extract_structured(
        self,
        prompt: str,
        schema: Type[BaseModel],
        **kwargs,
    ) -> LLMResponse:
        start = time.time()
        try:
            json_schema = schema.model_json_schema()
            system = kwargs.get("system", "")
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "format": json_schema,
                "options": {
                    "temperature": kwargs.get("temperature", self.temperature),
                    "num_ctx": self.num_ctx,
                    "num_predict": kwargs.get("max_tokens", self.max_tokens),
                },
                "think": False,
            }
            if system:
                payload["system"] = system

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()

            response_text = data.get("response", "")
            latency = (time.time() - start) * 1000

            try:
                parsed = json.loads(response_text)
                validated = schema.model_validate(parsed)
                return LLMResponse(
                    text=response_text,
                    structured=validated.model_dump(),
                    model=self.model,
                    provider="ollama",
                    tokens_used=data.get("eval_count", 0),
                    latency_ms=round(latency, 2),
                    success=True,
                )
            except Exception as parse_err:
                logger.warning(f"Structured parse failed, attempting repair: {parse_err}")
                repair_prompt = (
                    f"The following JSON is invalid. Fix it to match this schema:\n"
                    f"Schema: {json.dumps(json_schema, indent=2)}\n"
                    f"Invalid JSON: {response_text}\n"
                    f"Return ONLY valid JSON."
                )
                repair_resp = await self.generate(repair_prompt, think=False)
                if repair_resp.success:
                    try:
                        repaired = json.loads(repair_resp.text)
                        validated = schema.model_validate(repaired)
                        return LLMResponse(
                            text=repair_resp.text,
                            structured=validated.model_dump(),
                            model=self.model,
                            provider="ollama",
                            tokens_used=data.get("eval_count", 0),
                            latency_ms=round(latency, 2),
                            success=True,
                        )
                    except Exception:
                        pass

                return LLMResponse(
                    text=response_text,
                    model=self.model,
                    provider="ollama",
                    latency_ms=round(latency, 2),
                    success=False,
                    error=f"Failed to parse structured output: {parse_err}",
                )

        except Exception as e:
            latency = (time.time() - start) * 1000
            logger.error(f"Ollama structured extraction error: {e}")
            return LLMResponse(
                text="",
                model=self.model,
                provider="ollama",
                latency_ms=round(latency, 2),
                success=False,
                error=str(e),
            )

    async def health_check(self) -> Dict[str, Any]:
        try:
            start = time.time()
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(f"{self.base_url}/api/tags")
                resp.raise_for_status()
                data = resp.json()

            models = [m["name"] for m in data.get("models", [])]
            latency = (time.time() - start) * 1000
            has_model = any(self.model in m for m in models)

            return {
                "status": "healthy" if has_model else "degraded",
                "latency_ms": round(latency, 2),
                "models": models,
                "required_model": self.model,
                "model_available": has_model,
            }
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}

    def get_capabilities(self) -> Dict[str, Any]:
        return {
            "provider": "ollama",
            "model": self.model,
            "structured_output": True,
            "streaming": True,
            "tool_calling": False,
            "max_context": self.num_ctx,
        }
