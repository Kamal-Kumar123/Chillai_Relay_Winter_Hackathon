"""LLM provider factory with environment enforcement."""
from __future__ import annotations

from typing import Optional

from app.ai.base import BaseLLMProvider
from app.core.config import settings
from app.core.logging import logger


_provider_instance: Optional[BaseLLMProvider] = None


def get_llm_provider() -> BaseLLMProvider:
    global _provider_instance
    if _provider_instance is not None:
        return _provider_instance

    provider_name = settings.LLM_PROVIDER.lower()
    settings.validate_cloud_llm(provider_name)

    if provider_name == "ollama":
        from app.ai.providers.ollama_provider import OllamaProvider
        _provider_instance = OllamaProvider()
    elif provider_name == "bedrock":
        settings.validate_cloud_llm("bedrock")
        from app.ai.providers.bedrock_provider import BedrockProvider
        _provider_instance = BedrockProvider()
    elif provider_name == "groq":
        settings.validate_cloud_llm("groq")
        from app.ai.providers.groq_provider import GroqProvider
        _provider_instance = GroqProvider()
    else:
        raise ValueError(f"Unknown LLM provider: {provider_name}")

    logger.info(f"LLM provider initialized: {provider_name}")
    return _provider_instance


def reset_provider():
    global _provider_instance
    _provider_instance = None
