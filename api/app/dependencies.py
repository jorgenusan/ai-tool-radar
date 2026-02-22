from supabase import AsyncClient

from app.core.config import Settings, get_settings
from app.db.client import get_db_client


def get_app_settings() -> Settings:
    """Return application settings dependency."""
    return get_settings()


def get_db() -> AsyncClient:
    """Return initialized database client dependency."""
    return get_db_client()
