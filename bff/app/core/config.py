from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    # App
    APP_NAME: str = "SafePay BFF"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "postgresql://safepay:safepay_dev_password@localhost:5432/safepay"

    # Redis (optional)
    REDIS_URL: Optional[str] = "redis://localhost:6379/0"

    # RAG Service
    RAG_SERVICE_URL: str = "http://localhost:8001"

    # Policy Config
    POLICY_FILE: str = "../config/policy.yaml"
    POLICY_VERSION: str = "2025.11.0"

    # LLM (optional - for future enhancements)
    OPENAI_API_KEY: Optional[str] = None

    # CORS
    ALLOWED_ORIGINS: list = ["http://localhost:3000", "http://localhost:3001"]

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
