"""Groq LLM provider (OpenAI-compatible chat API)."""
from __future__ import annotations

import json
import re
import time
from typing import Any, AsyncIterator, Dict, Optional, Type

import httpx
from pydantic import BaseModel

from app.ai.base import BaseLLMProvider, LLMResponse
from app.core.config import settings
from app.core.logging import logger


def _strip_json_fences(text: str) -> str:
    text = text.strip()
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if match:
        return match.group(1).strip()
    return text


class GroqProvider(BaseLLMProvider):
    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        max_tokens: Optional[int] = None,
    ):
        self.api_key = api_key if api_key is not None else settings.GROQ_API_KEY
        self.base_url = settings.GROQ_BASE_URL.rstrip("/")
        self.model = model or settings.LLM_MODEL
        self.temperature = settings.LLM_TEMPERATURE
        self.max_tokens = max_tokens if max_tokens is not None else settings.LLM_MAX_OUTPUT_TOKENS
        self.timeout = settings.LLM_TIMEOUT_SECONDS
        if not self.api_key:
            raise ValueError("GROQ_API_KEY is required when using Groq")

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def generate(self, prompt: str, **kwargs) -> LLMResponse:
        start = time.time()
        try:
            system = kwargs.get("system", "")
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})

            # gpt-oss burns tokens on hidden reasoning — leave room for JSON content
            max_tokens = kwargs.get("max_tokens", self.max_tokens)
            if "gpt-oss" in self.model:
                max_tokens = max(max_tokens, 4096)

            payload: Dict[str, Any] = {
                "model": self.model,
                "messages": messages,
                "temperature": kwargs.get("temperature", self.temperature),
                "max_tokens": max_tokens,
            }
            if kwargs.get("json_mode"):
                payload["response_format"] = {"type": "json_object"}
            if "gpt-oss" in self.model:
                payload["reasoning_effort"] = "low"
                payload["include_reasoning"] = False

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=self._headers(),
                    json=payload,
                )
                if resp.status_code == 429:
                    raise RuntimeError("Groq rate limit (429)")
                resp.raise_for_status()
                data = resp.json()

            choice = (data.get("choices") or [{}])[0]
            message = choice.get("message") or {}
            text = (message.get("content") or "").strip()
            if not text:
                finish = choice.get("finish_reason")
                raise RuntimeError(
                    f"Empty Groq content (finish_reason={finish}). "
                    "Reasoning model likely exhausted max_tokens."
                )
            usage = data.get("usage") or {}
            latency = (time.time() - start) * 1000
            return LLMResponse(
                text=text,
                model=self.model,
                provider="groq",
                tokens_used=usage.get("total_tokens", 0),
                latency_ms=round(latency, 2),
                success=True,
            )
        except Exception as e:
            latency = (time.time() - start) * 1000
            logger.error(f"Groq generate error: {e}")
            return LLMResponse(
                text="",
                model=self.model,
                provider="groq",
                latency_ms=round(latency, 2),
                success=False,
                error=str(e),
            )

    async def generate_stream(self, prompt: str, **kwargs) -> AsyncIterator[str]:
        """Yield content tokens from Groq streaming chat completions."""
        system = kwargs.get("system", "")
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        max_tokens = kwargs.get("max_tokens", self.max_tokens)
        if "gpt-oss" in self.model:
            max_tokens = max(max_tokens, 4096)

        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": kwargs.get("temperature", self.temperature),
            "max_tokens": max_tokens,
            "stream": True,
        }
        if "gpt-oss" in self.model:
            payload["reasoning_effort"] = "low"
            payload["include_reasoning"] = False

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/chat/completions",
                headers=self._headers(),
                json=payload,
            ) as resp:
                if resp.status_code == 429:
                    raise RuntimeError("Groq rate limit (429)")
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data_str = line[6:].strip()
                    if data_str == "[DONE]":
                        break
                    try:
                        data = json.loads(data_str)
                    except json.JSONDecodeError:
                        continue
                    delta = ((data.get("choices") or [{}])[0].get("delta") or {})
                    content = delta.get("content") or ""
                    if content:
                        yield content

    async def extract_structured(
        self, prompt: str, schema: Type[BaseModel], **kwargs
    ) -> LLMResponse:
        json_schema = schema.model_json_schema()
        system = kwargs.pop(
            "system",
            "You extract structured data. Respond with valid JSON only. No markdown.",
        )
        augmented = (
            f"{prompt}\n\nRespond ONLY with valid JSON matching this schema:\n"
            f"{json.dumps(json_schema, indent=2)}"
        )
        resp = await self.generate(
            augmented, system=system, json_mode=True, **kwargs
        )
        if resp.success:
            try:
                parsed = json.loads(_strip_json_fences(resp.text))
                validated = schema.model_validate(parsed)
                resp.structured = validated.model_dump()
            except Exception as e:
                resp.success = False
                resp.error = f"Parse error: {e}"
        return resp

    async def health_check(self) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(
                    f"{self.base_url}/models",
                    headers=self._headers(),
                )
                resp.raise_for_status()
            return {
                "status": "healthy",
                "provider": "groq",
                "model": self.model,
            }
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}

    def get_capabilities(self) -> Dict[str, Any]:
        return {
            "provider": "groq",
            "model": self.model,
            "structured_output": True,
            "streaming": False,
            "tool_calling": False,
        }
