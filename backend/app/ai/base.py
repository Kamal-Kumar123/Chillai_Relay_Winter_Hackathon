"""Base LLM provider interface."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Type

from pydantic import BaseModel


class LLMResponse(BaseModel):
    text: str = ""
    structured: Optional[Dict[str, Any]] = None
    model: str = ""
    provider: str = ""
    tokens_used: int = 0
    latency_ms: float = 0.0
    success: bool = True
    error: Optional[str] = None


class BaseLLMProvider(ABC):
    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> LLMResponse:
        pass

    @abstractmethod
    async def extract_structured(
        self,
        prompt: str,
        schema: Type[BaseModel],
        **kwargs,
    ) -> LLMResponse:
        pass

    @abstractmethod
    async def health_check(self) -> Dict[str, Any]:
        pass

    @abstractmethod
    def get_capabilities(self) -> Dict[str, Any]:
        pass
