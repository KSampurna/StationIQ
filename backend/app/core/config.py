"""Application settings, loaded from environment variables (see .env.example / docs/08-deployment.md)."""
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    # --- App ---
    APP_NAME: str = "StationIQ API"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "info"

    # --- Postgres ---
    DATABASE_URL: str = "postgresql+asyncpg://stationiq:stationiq_dev@localhost:5432/stationiq"

    # --- Redis ---
    REDIS_URL: str = "redis://localhost:6379/0"

    # --- Auth ---
    JWT_SECRET_KEY: str = "change-me-to-a-random-32-byte-string"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # --- Object storage ---
    S3_ENDPOINT_URL: str = "http://localhost:9000"
    S3_BUCKET_NAME: str = "stationiq-assets"
    S3_ACCESS_KEY_ID: str = "stationiq"
    S3_SECRET_ACCESS_KEY: str = "stationiq_dev_secret"

    # --- CORS ---
    CORS_ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ALLOWED_ORIGINS.split(",") if o.strip()]

    # --- Chatbot ---
    CHAT_CONTEXT_TTL_SECONDS: int = 30 * 60  # 30 min idle TTL per docs/05-ai-chatbot-architecture.md
    CHAT_UNRESOLVED_TURN_ESCALATION_THRESHOLD: int = 2


@lru_cache
def get_settings() -> Settings:
    return Settings()
