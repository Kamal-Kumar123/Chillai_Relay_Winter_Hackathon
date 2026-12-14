"""Amazon Bedrock LLM provider (production)."""
from __future__ import annotations

import json
import time
from typing import Any, Dict, Optional, Type

from pydantic import BaseModel

from app.ai.base import BaseLLMProvider, LLMResponse
from app.core.config import settings
from app.core.logging import logger


class BedrockProvider(BaseLLMProvider):
    def __init__(self):
        self.model_id = settings.LLM_MODEL
        self.region = settings.AWS_REGION
        self._client = None

    def _get_client(self):
        if self._client is None:
            import boto3
            self._client = boto3.client("bedrock-runtime", region_name=self.region)
        return self._client

    async def generate(self, prompt: str, **kwargs) -> LLMResponse:
        start = time.time()
        try:
            client = self._get_client()
            system = kwargs.get("system", "")
            messages = [{"role": "user", "content": [{"text": prompt}]}]
            params = {
                "modelId": self.model_id,
                "messages": messages,
                "inferenceConfig": {
                    "maxTokens": kwargs.get("max_tokens", settings.LLM_MAX_OUTPUT_TOKENS),
                    "temperature": kwargs.get("temperature", settings.LLM_TEMPERATURE),
                },
            }
            if system:
                params["system"] = [{"text": system}]

            response = client.converse(**params)
            output = response.get("output", {})
            text = ""
            if "message" in output:
                for block in output["message"].get("content", []):
                    if "text" in block:
                        text += block["text"]

            latency = (time.time() - start) * 1000
            usage = response.get("usage", {})
            return LLMResponse(
                text=text,
                model=self.model_id,
                provider="bedrock",
                tokens_used=usage.get("totalTokens", 0),
                latency_ms=round(latency, 2),
                success=True,
            )
        except Exception as e:
            latency = (time.time() - start) * 1000
            logger.error(f"Bedrock generate error: {e}")
            return LLMResponse(
                text="",
                model=self.model_id,
                provider="bedrock",
                latency_ms=round(latency, 2),
                success=False,
                error=str(e),
            )

    async def extract_structured(
        self, prompt: str, schema: Type[BaseModel], **kwargs
    ) -> LLMResponse:
        json_schema = schema.model_json_schema()
        augmented = (
            f"{prompt}\n\nRespond ONLY with valid JSON matching this schema:\n"
            f"{json.dumps(json_schema, indent=2)}"
        )
        resp = await self.generate(augmented, **kwargs)
        if resp.success:
            try:
                parsed = json.loads(resp.text)
                validated = schema.model_validate(parsed)
                resp.structured = validated.model_dump()
            except Exception as e:
                resp.success = False
                resp.error = f"Parse error: {e}"
        return resp

    async def health_check(self) -> Dict[str, Any]:
        try:
            client = self._get_client()
            return {"status": "healthy", "provider": "bedrock", "model": self.model_id}
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}

    def get_capabilities(self) -> Dict[str, Any]:
        return {
            "provider": "bedrock",
            "model": self.model_id,
            "structured_output": True,
            "streaming": True,
            "tool_calling": True,
        }
