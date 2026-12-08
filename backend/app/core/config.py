"""Application settings loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import List
from urllib.parse import parse_qsl, quote, urlencode

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
ENV_FILE_PATH = BACKEND_DIR / ".env"


class Settings(BaseSettings):
    """Central configuration for InterviewArena backend."""

    APP_NAME: str = "InterviewArena API"
    APP_ENV: str = "development"
    DEBUG: bool = True

    DATABASE_URL: str = (
        "postgresql+psycopg2://postgres:postgres@localhost:5432/interview_arena"
    )

    JWT_SECRET_KEY: str = "dev-only-insecure-secret-change-in-env"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    AI_PROVIDER: str = "openai"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE_PATH),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("DATABASE_URL")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        """Normalize scheme, strip unsupported pgbouncer param, and encode '@' in passwords."""
        cleaned = value.strip()
        if cleaned.startswith("postgres://"):
            cleaned = "postgresql+psycopg2://" + cleaned[len("postgres://") :]
        elif cleaned.startswith("postgresql://"):
            cleaned = "postgresql+psycopg2://" + cleaned[len("postgresql://") :]

        if "://" in cleaned:
            scheme, rest = cleaned.split("://", 1)
            if "/" in rest:
                authority, path_part = rest.split("/", 1)
                suffix = "/" + path_part
            else:
                authority, suffix = rest, ""

            if authority.count("@") > 1:
                userinfo, host_part = authority.rsplit("@", 1)
                if ":" in userinfo:
                    user, password = userinfo.split(":", 1)
                    encoded_pw = quote(password, safe="%")
                    authority = f"{user}:{encoded_pw}@{host_part}"

            if "?" in suffix:
                path_only, query_str = suffix.split("?", 1)
                filtered_params = [
                    (k, v)
                    for k, v in parse_qsl(query_str, keep_blank_values=True)
                    if k.lower() != "pgbouncer"
                ]
                suffix = (
                    f"{path_only}?{urlencode(filtered_params)}"
                    if filtered_params
                    else path_only
                )

            cleaned = f"{scheme}://{authority}{suffix}"

        return cleaned

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse comma-separated CORS origins into a clean list."""
        return [
            origin.strip()
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
