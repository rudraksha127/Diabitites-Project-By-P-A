"""MIND-DM Core Configuration Module.

Provides type-safe, environment-aware configuration via Pydantic Settings.
Guarantees strict secret redaction and fails fast if insecure settings are
detected in production.
"""

from __future__ import annotations

import os
from enum import Enum
from typing import Any, List, Union
from pydantic import AliasChoices, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class EnvironmentEnum(str, Enum):
    """Execution environment tiers."""
    DEVELOPMENT = "development"
    TEST = "test"
    STAGING = "staging"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """Application settings conforming to 12-factor application methodology."""

    model_config = SettingsConfigDict(
        env_file=(".env", ".env.production"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application Metadata
    APP_NAME: str = "MIND-DM"
    APP_VERSION: str = "2.0.0"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: EnvironmentEnum = Field(
        default=EnvironmentEnum.DEVELOPMENT,
        validation_alias=AliasChoices("ENVIRONMENT", "MIND_DM_ENV"),
    )
    DEBUG: bool = False
    AUTH_ENABLED: bool = True

    @field_validator("DEBUG", mode="before")
    @classmethod
    def parse_debug(cls, v: Any) -> bool:
        if isinstance(v, bool):
            return v
        if isinstance(v, str):
            return v.strip().lower() in ("true", "1", "yes", "t", "debug")
        return False

    @field_validator("AUTH_ENABLED", mode="before")
    @classmethod
    def parse_auth_enabled(cls, v: Any) -> bool:
        if isinstance(v, bool):
            return v
        if isinstance(v, str):
            return v.strip().lower() in ("true", "1", "yes", "t")
        return True

    # Server Networking
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    CORS_ORIGINS: Union[List[str], str] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://localhost:5173",
            "https://app.mind-dm.in",
        ]
    )

    @field_validator("CORS_ORIGINS")
    @classmethod
    def parse_cors_origins(cls, v: Any) -> List[str]:
        if isinstance(v, list):
            return [str(item).strip() for item in v if item]
        if isinstance(v, str):
            v = v.strip()
            if not v:
                return []
            if v.startswith("[") and v.endswith("]"):
                try:
                    import json
                    parsed = json.loads(v)
                    if isinstance(parsed, list):
                        return [str(item).strip() for item in parsed if item]
                except Exception:
                    pass
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return []

    # Security & Cryptography
    SECRET_KEY: str = Field(
        default="insecure-dev-secret-key-change-in-production-min32chars",
        description="Secret key for JWT token signing. Must be replaced in production.",
    )
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Data Platform & Cloud Topology (Cloudflare Edge & Zoho Cloud India Sovereign Infrastructure)
    DATABASE_URL: str = "postgresql://mind_dm_app:change_me@localhost:5432/mind_dm_prod"
    CLOUD_REGION: str = "Cloudflare Edge & Zoho Cloud (India Data Centers)"
    AWS_REGION: str = "Cloudflare Edge & Zoho Cloud (India Data Centers)"  # Preserved as backward-compatible alias

    # Regulatory & Clinical Invariants
    NON_DEVICE_CDS_DISCLAIMER: str = (
        "Informational Decision Support Only. Treat the Patient, Not the Prediction. "
        "Not an autonomous diagnostic device under US FDA 520(o) and CDSCO Medical Device Rules 2017."
    )
    IS_DIAGNOSTIC: bool = False

    # Observability
    LOG_LEVEL: str = "INFO"

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_production_secret(cls, v: str, info: Any) -> str:
        """Prevent insecure placeholder keys from being used in production."""
        values = info.data
        env = values.get("ENVIRONMENT", EnvironmentEnum.DEVELOPMENT)
        if env == EnvironmentEnum.PRODUCTION:
            if len(v) < 32 or "insecure" in v.lower() or "change" in v.lower():
                raise ValueError(
                    "FATAL SECURITY VIOLATION: Production requires a cryptographically strong "
                    "SECRET_KEY of at least 32 characters without placeholder tokens."
                )
        return v

    def __repr__(self) -> str:
        """Redact sensitive fields from string representation."""
        return (
            f"Settings(APP_NAME='{self.APP_NAME}', APP_VERSION='{self.APP_VERSION}', "
            f"ENVIRONMENT='{self.ENVIRONMENT.value}', SECRET_KEY='[REDACTED]', "
            f"CLOUD_REGION='{self.CLOUD_REGION}')"
        )


# Global singleton instance
settings = Settings()
