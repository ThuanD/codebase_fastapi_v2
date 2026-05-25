"""Application configuration loaded from environment via pydantic-settings."""

from __future__ import annotations

import json
from typing import Annotated, Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings.

    Environment variables are loaded from `.env` in the project root and
    from the real process environment (env vars win over file values).
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # --- Application ---------------------------------------------------------
    APP_NAME: str = "FastAPI Boilerplate"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # --- Server --------------------------------------------------------------
    HOST: str = "0.0.0.0"  # nosec B104 — intentional container bind
    PORT: int = 8000

    # --- Database ------------------------------------------------------------
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    # --- Redis ---------------------------------------------------------------
    REDIS_URL: str
    REDIS_CACHE_TTL: int = 3600  # seconds

    # --- Security ------------------------------------------------------------
    SECRET_KEY: str = Field(..., min_length=32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # --- CORS ----------------------------------------------------------------
    # NoDecode disables pydantic-settings' default JSON parsing for these list
    # fields so our `_split_csv` validator can accept either JSON arrays or
    # comma-separated strings from environment variables.
    ALLOWED_ORIGINS: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://localhost:8000"]
    )
    ALLOWED_METHODS: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    )
    ALLOWED_HEADERS: Annotated[list[str], NoDecode] = Field(default_factory=lambda: ["*"])

    # --- Rate limiting (consumed by Plan 4 middleware) -----------------------
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60  # seconds

    # --- Logging -------------------------------------------------------------
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    # --- Celery --------------------------------------------------------------
    CELERY_BROKER_URL: str
    CELERY_RESULT_BACKEND: str
    CELERY_TASK_SERIALIZER: str = "json"

    # --- Email (optional — enabled in Plan 3) --------------------------------
    SMTP_HOST: str | None = None
    SMTP_PORT: int | None = None
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    EMAILS_FROM_EMAIL: str | None = None

    # --- Validators ----------------------------------------------------------
    @field_validator("ALLOWED_ORIGINS", "ALLOWED_METHODS", "ALLOWED_HEADERS", mode="before")
    @classmethod
    def _split_csv(cls, v: Any) -> Any:
        """Accept either a JSON array or a comma-separated string in env vars."""
        if isinstance(v, str):
            stripped = v.strip()
            if stripped.startswith("["):
                return json.loads(stripped)
            return [item.strip() for item in stripped.split(",") if item.strip()]
        return v

    @field_validator("LOG_FORMAT")
    @classmethod
    def _log_format_enum(cls, v: str) -> str:
        allowed = {"json", "console", "plain"}
        if v not in allowed:
            raise ValueError(f"LOG_FORMAT must be one of {allowed}, got {v!r}")
        return v


settings = Settings()
