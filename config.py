"""Application settings, read from environment variables or a local .env file."""

import secrets

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./product.db"

    # Without a SECRET_KEY, a random one is made at startup, so every restart
    # logs everyone out. Set it in .env to keep tokens valid.
    secret_key: str = Field(
        default_factory=lambda: secrets.token_urlsafe(32), min_length=32
    )
    token_minutes: int = Field(default=30, gt=0)

    # Demo login for local use. Override both in .env for anything else.
    admin_username: str = "admin"
    admin_password: str = "admin123"


settings = Settings()
