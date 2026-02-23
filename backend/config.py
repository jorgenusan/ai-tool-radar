import tomllib
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

with open(Path(__file__).parent / "pyproject.toml", "rb") as _f:
    _APP_VERSION: str = tomllib.load(_f)["project"]["version"]


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "AI Tool Radar API"
    app_version: str = _APP_VERSION
    api_prefix: str = "/v1"

    supabase_url: str = ""
    supabase_secret_key: str = ""

    embedding_model: str = "openai:text-embedding-3-small"
    openai_api_key: str = ""
    openai_chat_model: str = "gpt-4.1-mini"
    openai_classifier_model: str = "gpt-4.1-mini"
    embeddings_timeout_seconds: float = 15.0
    embeddings_max_retries: int = 1
    llm_timeout_seconds: float = 20.0
    llm_max_retries: int = 1
    jina_api_key: str = ""
    jina_timeout_seconds: float = 20.0
    jina_max_retries: int = 1
    cors_allow_origins: str = ""
    app_env: str = "development"

    # Ingestion & Logic
    ingestion_confidence_threshold: float = 0.7
    chat_similarity_threshold: float = 0.25
    prompt_version: str = "v2"

    def cors_origins_list(self) -> list[str]:
        """Return configured CORS origins as a normalized list."""
        origins = [origin.strip() for origin in self.cors_allow_origins.split(",")]
        return [origin for origin in origins if origin]

    def validate_config(self) -> None:
        """Validate that required configuration is present."""
        if not self.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is required")
        if not self.jina_api_key:
            raise RuntimeError("JINA_API_KEY is required")
        if not self.supabase_url:
            raise RuntimeError("SUPABASE_URL is required")
        if not self.supabase_secret_key:
            raise RuntimeError("SUPABASE_SECRET_KEY is required")


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
