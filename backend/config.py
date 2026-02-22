from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "AI Tool Radar API"
    app_version: str = "0.1.0"
    api_prefix: str = "/v1"

    supabase_url: str = ""
    supabase_service_role_key: str = ""

    embedding_model: str = "openai:text-embedding-3-small"
    openai_api_key: str = ""
    embeddings_timeout_seconds: float = 15.0
    embeddings_max_retries: int = 1
    allow_stub_embeddings_fallback: bool = True
    jina_api_key: str = ""
    jina_timeout_seconds: float = 20.0
    jina_max_retries: int = 1
    cors_allow_origins: str = ""
    app_env: str = "development"

    def cors_origins_list(self) -> list[str]:
        """Return configured CORS origins as a normalized list."""
        origins = [origin.strip() for origin in self.cors_allow_origins.split(",")]
        return [origin for origin in origins if origin]


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
