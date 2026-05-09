"""
PrimeTrade Backend - Configuration Module

Centralised settings management using Pydantic BaseSettings.
All configuration is loaded from environment variables / .env file.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

    # ── Application ──────────────────────────────────────────────
    APP_NAME: str = "PrimeTrade Task Manager"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # ── Database ─────────────────────────────────────────────────
    DATABASE_URL: str = "sqlite:///./primetrade.db"

    # ── JWT ──────────────────────────────────────────────────────
    SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # ── CORS ─────────────────────────────────────────────────────
    FRONTEND_URL: str = "http://localhost:5500"


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings singleton."""
    return Settings()
