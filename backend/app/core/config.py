from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Footwear Store API"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = True

    api_prefix: str = "/api/v1"
    frontend_url: str = "http://localhost:5173"

    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 60 * 24 * 7
    verify_token_expire_minutes: int = 60 * 24
    reset_token_expire_minutes: int = 30
    algorithm: str = "HS256"

    database_url: str = "postgresql+psycopg2://postgres:Himanshu%401@localhost:5432/footwear_store"

    cors_origins_raw: str = "http://localhost:5173,http://localhost:4173"

    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = "himanshuks062@gmail.com"
    smtp_use_tls: bool = False

    s3_endpoint_url: str = "http://minio:9000"
    s3_access_key_id: str = "minioadmin"
    s3_secret_access_key: str = "minioadmin"
    s3_bucket_name: str = "footwear-assets"
    s3_region_name: str = "us-east-1"
    s3_public_url: str = "http://localhost:9000/footwear-assets"

    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""

    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""
    razorpay_webhook_secret: str = ""

    tax_rate: float = 0.12
    rate_limit_window_seconds: int = 60
    rate_limit_max_requests: int = 120

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @field_validator("cors_origins_raw")
    @classmethod
    def ensure_not_empty(cls, value: str) -> str:
        return value or "http://localhost:5173"

    @field_validator("debug", mode="before")
    @classmethod
    def coerce_debug_value(cls, value):
        if isinstance(value, bool):
            return value
        if value is None:
            return True
        text = str(value).strip().lower()
        if text in {"1", "true", "yes", "on", "dev", "development"}:
            return True
        if text in {"0", "false", "no", "off", "prod", "production", "release"}:
            return False
        return value

    @property
    def cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins_raw.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
