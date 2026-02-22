from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.api.router import api_router
from backend.config import get_settings
from backend.db.client import close_db_client, init_db_client
from backend.error_handlers import register_error_handlers
from backend.logging import request_logging_middleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown lifecycle."""
    settings = get_settings()
    if settings.supabase_url and settings.supabase_service_role_key:
        await init_db_client(settings)
    yield
    await close_db_client()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version=settings.app_version, lifespan=lifespan)
    register_error_handlers(app)
    app.middleware("http")(request_logging_middleware)
    app.include_router(api_router, prefix=settings.api_prefix)
    return app


app = create_app()
