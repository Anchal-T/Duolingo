"""Configuration for the Duolingo clone backend."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, overridable through environment variables."""

    model_config = SettingsConfigDict(env_prefix="DUOLINGO_", env_file=".env", extra="ignore")

    app_name: str = "Duolingo Clone API"
    debug: bool = False

    # Security — override in any deployed environment; must be >= 32 bytes.
    secret_key: str = "change-me-in-production-0123456789abcdef"
    access_token_minutes: int = 15
    refresh_token_days: int = 30
    access_cookie_name: str = "access_token"
    refresh_cookie_name: str = "refresh_token"
    cookie_secure: bool = False  # Set True behind HTTPS in production
    cookie_samesite: Literal["lax", "strict", "none"] = "lax"

    # Database
    database_url: str = "sqlite:///./data/duolingo.db"

    # Gamification defaults
    max_hearts: int = 5
    heart_regen_minutes: int = 30
    daily_goal_xp: int = 10
    legendary_time_seconds: int = 90
    legendary_lives: int = 3
    legendary_xp: int = 20

    # Seed pipeline
    auto_seed: bool = True
    seed_credentials_password: str = "password123"

    # Networking
    cors_origins: list[str] = ["http://localhost:3000"]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
