from __future__ import annotations

from supabase import AsyncClient, acreate_client

from backend.config import Settings

_db_client: AsyncClient | None = None


async def init_db_client(settings: Settings) -> AsyncClient:
    """Initialize and cache the shared Supabase async client."""
    global _db_client
    if _db_client is not None:
        return _db_client

    if not settings.supabase_url or not settings.supabase_service_role_key:
        raise RuntimeError("Supabase settings are not configured")

    _db_client = await acreate_client(settings.supabase_url, settings.supabase_service_role_key)
    return _db_client


def get_db_client() -> AsyncClient:
    """Return the initialized Supabase async client."""
    if _db_client is None:
        raise RuntimeError("Supabase client is not initialized")
    return _db_client


def get_db() -> AsyncClient:
    """FastAPI dependency alias for the initialized Supabase client."""
    return get_db_client()


async def close_db_client() -> None:
    """Close the shared Supabase client if available."""
    global _db_client
    _db_client = None
