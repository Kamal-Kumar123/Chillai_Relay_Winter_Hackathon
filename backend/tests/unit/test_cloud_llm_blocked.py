"""Tests proving cloud LLM providers cannot be invoked in development."""
import pytest
from app.core.config import Settings


def test_cloud_llm_blocked_in_dev():
    s = Settings(APP_ENV="development", ALLOW_CLOUD_LLM=False)
    with pytest.raises(ValueError, match="Cloud LLM provider"):
        s.validate_cloud_llm("bedrock")


def test_cloud_llm_blocked_gemini():
    s = Settings(APP_ENV="development", ALLOW_CLOUD_LLM=False)
    with pytest.raises(ValueError, match="Cloud LLM provider"):
        s.validate_cloud_llm("gemini")


def test_cloud_llm_blocked_groq():
    s = Settings(APP_ENV="development", ALLOW_CLOUD_LLM=False)
    with pytest.raises(ValueError, match="Cloud LLM provider"):
        s.validate_cloud_llm("groq")


def test_cloud_llm_allowed_when_flag_true():
    s = Settings(APP_ENV="development", ALLOW_CLOUD_LLM=True)
    s.validate_cloud_llm("groq")
    s.validate_cloud_llm("bedrock")


def test_ollama_allowed_in_dev():
    s = Settings(APP_ENV="development", ALLOW_CLOUD_LLM=False)
    s.validate_cloud_llm("ollama")


def test_production_rejects_dev_auth():
    s = Settings(APP_ENV="production", DEV_AUTH_ENABLED=True, APP_DEBUG=False, AWS_ACCESS_KEY_ID="real")
    with pytest.raises(ValueError, match="DEV_AUTH_ENABLED"):
        s.validate_production()


def test_production_rejects_dummy_creds():
    s = Settings(APP_ENV="production", DEV_AUTH_ENABLED=False, APP_DEBUG=False, AWS_ACCESS_KEY_ID="local")
    with pytest.raises(ValueError, match="Dummy AWS"):
        s.validate_production()
