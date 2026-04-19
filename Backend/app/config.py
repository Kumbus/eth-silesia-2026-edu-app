from functools import lru_cache
from pathlib import Path

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _read_secret_file(env_name: str) -> str | None:
    """Read a Docker secret from /run/secrets/ or from a *_FILE env var."""
    import os

    file_env = os.environ.get(f"{env_name}_FILE")
    if file_env:
        path = Path(file_env)
        if path.is_file():
            return path.read_text().strip()
    return None


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application
    APP_NAME: str = "Hackathon Backend"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    @field_validator("SECRET_KEY", mode="after")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        if len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters long")
        return v

    # Database
    DATABASE_URL: str = ""
    POSTGRES_DB: str = "hackathon_db"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str = "db"
    POSTGRES_PORT: int = 5432

    # CORS
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000"]
    FRONTEND_URL: str = "http://localhost:3000"

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_allowed_origins(cls, v: str | list[str]) -> list[str]:
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    @field_validator("DEBUG", mode="before")
    @classmethod
    def parse_debug(cls, v: bool | str) -> bool | str:
        if isinstance(v, str):
            normalized = v.strip().lower()
            if normalized in {"release", "prod", "production"}:
                return False
            if normalized in {"debug", "dev", "development"}:
                return True
        return v

    # Google OAuth (optional — leave empty to disable)
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = ""

    # Facebook OAuth (optional — leave empty to disable)
    FACEBOOK_CLIENT_ID: str = ""
    FACEBOOK_CLIENT_SECRET: str = ""
    FACEBOOK_REDIRECT_URI: str = ""

    # Seasons
    SEASON_DURATION_HOURS: float = 168.0
    SEASON_WORKER_INTERVAL_SECONDS: float = 60.0

    # Rate limiting
    RATE_LIMIT_DEFAULT: str = "100/minute"
    RATE_LIMIT_AUTH: str = "10/minute"
    RATE_LIMIT_FINANCIAL: str = "20/minute"

    # LM Studio
    LLM_BASE_URL: str = "http://127.0.0.1:1234/v1"
    LLM_API_KEY: str
    LLM_EVENT_MODEL: str = ""
    LLM_AGENT_MODEL: str = ""
    LLM_TIMEOUT_SECONDS: float = 180.0
    LLM_PROMPTS_DIR: Path = Path(__file__).resolve().parent / "prompts"
    AGENT_LOOP_ENABLED: bool = True
    AGENT_LOOP_INTERVAL_SECONDS: float = 120.0

    @model_validator(mode="after")
    def ensure_database_url(self) -> "Settings":
        if not self.DATABASE_URL:
            self.DATABASE_URL = (
                "postgresql+asyncpg://"
                f"{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
                f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
            )
        return self

    @model_validator(mode="after")
    def validate_cors_credentials(self) -> "Settings":
        if "*" in self.ALLOWED_ORIGINS:
            raise ValueError(
                "ALLOWED_ORIGINS must not contain '*' — wildcard origins with credentials are insecure"
            )
        return self

    @model_validator(mode="after")
    def validate_production_urls(self) -> "Settings":
        if self.ENVIRONMENT != "development":
            if not self.LLM_BASE_URL.startswith("https://"):
                import logging
                logging.getLogger(__name__).warning(
                    "LLM_BASE_URL should use HTTPS in production: %s", self.LLM_BASE_URL
                )
        return self


@lru_cache
def get_settings() -> Settings:
    import os
    # Support Docker secrets: read SECRET_KEY from file if SECRET_KEY_FILE is set
    secret_from_file = _read_secret_file("SECRET_KEY")
    if secret_from_file and not os.environ.get("SECRET_KEY"):
        os.environ["SECRET_KEY"] = secret_from_file
    return Settings()


settings = get_settings()


settings = get_settings()
