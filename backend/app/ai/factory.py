"""LLM provider factory with environment enforcement."""
from __future__ import annotations

from typing import Optional

from app.ai.base import BaseLLMProvider
from app.core.config import settings
from app.core.logging import logger


_provider_instance: Optional[BaseLLMProvider] = None
_knowledge_provider_instance: Optional[BaseLLMProvider] = None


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


def get_knowledge_llm() -> BaseLLMProvider:
    """Dedicated Knowledge chatbot LLM (Groq gpt-oss by default). Never Bedrock."""
    global _knowledge_provider_instance
    if _knowledge_provider_instance is not None:
        return _knowledge_provider_instance

    provider_name = (settings.KNOWLEDGE_LLM_PROVIDER or "groq").lower()
    if provider_name == "bedrock":
        raise ValueError("Bedrock is not supported for Knowledge chat")

    settings.validate_cloud_llm(provider_name)

    if provider_name == "groq":
        from app.ai.providers.groq_provider import GroqProvider

        api_key = (settings.KNOWLEDGE_GROQ_API_KEY or settings.GROQ_API_KEY or "").strip()
        if not api_key:
            raise ValueError("GROQ_API_KEY (or KNOWLEDGE_GROQ_API_KEY) required for Knowledge chat")
        _knowledge_provider_instance = GroqProvider(
            model=settings.KNOWLEDGE_LLM_MODEL,
            api_key=api_key,
            max_tokens=settings.KNOWLEDGE_MAX_OUTPUT_TOKENS,
        )
    elif provider_name == "ollama":
        from app.ai.providers.ollama_provider import OllamaProvider

        _knowledge_provider_instance = OllamaProvider()
    else:
        raise ValueError(f"Unknown Knowledge LLM provider: {provider_name}")

    logger.info(
        "Knowledge LLM initialized: %s / %s",
        provider_name,
        getattr(_knowledge_provider_instance, "model", settings.KNOWLEDGE_LLM_MODEL),
    )
    return _knowledge_provider_instance


def reset_provider():
    global _provider_instance, _knowledge_provider_instance
    _provider_instance = None
    _knowledge_provider_instance = None
