"""Application configuration using pydantic-settings."""
from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    APP_NAME: str = "Chillai Relay"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    API_PREFIX: str = "/api/v1"

    # LLM — ollama | bedrock | groq (switch via LLM_PROVIDER; Bedrock kept for AWS hackathon)
    LLM_PROVIDER: str = "ollama"
    LLM_MODEL: str = "qwen3:8b"
    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    GROQ_API_KEY: str = ""
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    LLM_TEMPERATURE: float = 0.1
    LLM_CONTEXT_LENGTH: int = 8192
    LLM_MAX_OUTPUT_TOKENS: int = 1024
    LLM_TIMEOUT_SECONDS: int = 120
    ALLOW_CLOUD_LLM: bool = False

    # AWS / DynamoDB
    AWS_REGION: str = "ap-south-1"
    AWS_ACCESS_KEY_ID: str = "local"
    AWS_SECRET_ACCESS_KEY: str = "local"
    DYNAMODB_ENDPOINT_URL: Optional[str] = "http://127.0.0.1:8001"
    DYNAMODB_TABLE_PREFIX: str = "chillai-dev"

    # Storage — default to monorepo /data (works whether cwd is backend/ or root)
    STORAGE_PROVIDER: str = "local"
    LOCAL_STORAGE_PATH: str = str(Path(__file__).resolve().parents[3] / "data")

    # RAG / Knowledge chatbot
    RAG_ENABLED: bool = True
    RAG_TOP_K: int = 5
    KNOWLEDGE_LLM_PROVIDER: str = "groq"
    KNOWLEDGE_LLM_MODEL: str = "openai/gpt-oss-120b"
    KNOWLEDGE_GROQ_API_KEY: str = ""  # optional; falls back to GROQ_API_KEY
    KNOWLEDGE_MAX_OUTPUT_TOKENS: int = 2048
    KNOWLEDGE_EXTRACTIVE_FALLBACK: bool = True
    KNOWLEDGE_CHAT_MEMORY_TURNS: int = 8

    # Agent
    AGENT_ENABLED: bool = True
    AGENT_MAX_TOOL_CALLS: int = 8

    # Optimiser
    OPTIMISER: str = "cp_sat"
    OPTIMISER_TIMEOUT_SECONDS: int = 5

    # Weather — open_meteo for live Open-Meteo; fixture for offline/demo/tests
    WEATHER_PROVIDER: str = "open_meteo"
    WEATHER_BASE_URL: str = "https://api.open-meteo.com/v1/forecast"
    WEATHER_CACHE_MINUTES: int = 30

    # Notifications
    NOTIFICATION_PROVIDER: str = "local"

    # Receipt share — EmailJS (server-side) + Fast2SMS (India SMS jugaad)
    EMAILJS_SERVICE_ID: str = ""
    EMAILJS_TEMPLATE_ID: str = ""
    EMAILJS_PUBLIC_KEY: str = ""
    EMAILJS_PRIVATE_KEY: str = ""  # optional; improves server send
    FAST2SMS_API_KEY: str = ""
    RECEIPT_NOTIFY_EMAIL: str = ""  # fallback inbox when phone-only + no SMS key


    # Auth
    AUTH_PROVIDER: str = "google"  # google | development
    DEV_AUTH_ENABLED: bool = True  # X-User-Id fallback for tests only
    GOOGLE_CLIENT_ID: str = ""
    JWT_SECRET: str = "chillai-dev-jwt-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_HOURS: int = 24
    # Comma-separated emails that may become coordinator without approval
    COORDINATOR_BOOTSTRAP_EMAILS: str = ""

    def get_coordinator_bootstrap_emails(self) -> List[str]:
        return [
            e.strip().lower()
            for e in self.COORDINATOR_BOOTSTRAP_EMAILS.split(",")
            if e.strip()
        ]

    # CORS
    CORS_ORIGINS: str = '["http://localhost:5173"]'

    # Timezone
    APP_TIMEZONE: str = "Asia/Kolkata"
    DEMO_MODE: bool = True

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors(cls, v):
        if isinstance(v, str):
            try:
                return v
            except Exception:
                return '["http://localhost:5173"]'
        return v

    def get_cors_origins(self) -> List[str]:
        try:
            return json.loads(self.CORS_ORIGINS)
        except Exception:
            return ["http://localhost:5173"]

    @property
    def is_development(self) -> bool:
        return self.APP_ENV == "development"

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    def validate_production(self):
        if self.is_production:
            if self.DEV_AUTH_ENABLED:
                raise ValueError("DEV_AUTH_ENABLED must be false in production")
            if self.AWS_ACCESS_KEY_ID == "local":
                raise ValueError("Dummy AWS credentials in production")
            if self.APP_DEBUG:
                raise ValueError("APP_DEBUG must be false in production")

    def validate_cloud_llm(self, provider: str):
        if not self.ALLOW_CLOUD_LLM and provider != "ollama":
            raise ValueError(
                f"Cloud LLM provider '{provider}' blocked. "
                f"ALLOW_CLOUD_LLM={self.ALLOW_CLOUD_LLM}"
            )

    def get_table_name(self, table: str) -> str:
        return f"{self.DYNAMODB_TABLE_PREFIX}-{table}"

    def get_data_path(self) -> Path:
        return Path(self.LOCAL_STORAGE_PATH).resolve()


settings = Settings()
