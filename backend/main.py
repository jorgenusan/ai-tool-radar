from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.router import api_router
from backend.config import get_settings
from backend.db.client import close_db_client, init_db_client
from backend.error_handlers import register_error_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown lifecycle."""
    settings = get_settings()
    settings.validate_ai_required()
    if settings.supabase_url and settings.supabase_service_role_key:
        await init_db_client(settings)
    yield
    await close_db_client()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    docs_url = "/docs" if settings.app_env == "development" else None
    redoc_url = "/redoc" if settings.app_env == "development" else None
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
        docs_url=docs_url,
        redoc_url=redoc_url,
    )
    register_error_handlers(app)
    cors_origins = settings.cors_origins_list()
    if cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=cors_origins,
            allow_credentials=False,
            allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
            allow_headers=["Authorization", "Content-Type"],
        )
    app.include_router(api_router, prefix=settings.api_prefix)
    return app


app = create_app()
