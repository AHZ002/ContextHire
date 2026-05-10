from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from pathlib import Path

ENV_PATH = Path(__file__).parent.parent.parent / ".env"


class Settings(BaseSettings):
    # Application
    ENVIRONMENT: str = "development"
    APP_NAME: str = "ContextHire"

    # Database — Neon PostgreSQL
    DATABASE_URL: str

    # Clerk Auth
    CLERK_PUBLIC_KEY: str = ""
    CLERK_SECRET_KEY: str = ""

    # Groq LLM
    GROQ_API_KEY: str = ""

    # LangSmith Observability
    LANGCHAIN_TRACING_V2: str = "true"
    LANGCHAIN_API_KEY: str = ""
    LANGCHAIN_PROJECT: str = "ContextHire"

    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()