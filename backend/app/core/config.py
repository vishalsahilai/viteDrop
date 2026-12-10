from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)
    app_name: str = "vitaDrop"
    app_version: str = "1.0.0"
    app_env: Literal["development", "test", "production"] = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"
    postgres_host: str = "db"
    postgres_db: str = "lifelink"
    postgres_user: str = "lifelink_user"
    postgres_password: str
    database_url: str = ""
    secret_key: str = Field(min_length=32)
    access_token_expire_minutes: int = Field(default=30, ge=1, le=120)
    refresh_token_expire_days: int = Field(default=7, ge=1, le=90)
    frontend_url: str = "http://localhost:3000"
    cors_origins: list[str] = ["http://localhost:3000"]
    cookie_secure: bool = False
    cookie_samesite: Literal["lax", "strict", "none"] = "lax"
    ai_provider: Literal["none", "openai", "gemini"] = "none"
    ai_model: str = ""
    openai_api_key: str = ""
    gemini_api_key: str = ""
    chatbot_enabled: bool = True
    chatbot_max_history: int = Field(default=20, ge=1, le=100)
    chatbot_max_tokens: int = Field(default=1000, ge=100, le=4000)
    chatbot_timeout_seconds: int = Field(default=30, ge=1, le=60)
    chatbot_max_tool_calls: int = Field(default=5, ge=1, le=10)
    seed_admin_email: str = "admin@lifelink.example"
    seed_admin_password: str = ""
    seed_demo_data: bool = False
    demo_password: str = ""
    log_level: str = "INFO"

    @model_validator(mode="after")
    def secure_production(self):
        if self.database_url and not self.database_url.startswith("postgresql+psycopg://"):
            raise ValueError("DATABASE_URL must use PostgreSQL with Psycopg 3")
        if self.cookie_samesite == "none" and not self.cookie_secure:
            raise ValueError("SameSite=None requires secure cookies")
        if "*" in self.cors_origins:
            raise ValueError("Explicit CORS origins required")
        if self.app_env == "production" and (not self.cookie_secure or self.debug or self.seed_demo_data):
            raise ValueError("Production requires secure cookies, no debug, no demo seed")
        return self

    @property
    def db_url(self):
        return self.database_url or URL.create(
            "postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password,
            host=self.postgres_host,
            database=self.postgres_db,
        )


@lru_cache
def get_settings():
    return Settings()
