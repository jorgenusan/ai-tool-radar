from fastapi import APIRouter

from api.routers import chat, health, ingest, resources
from config import get_settings

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(resources.router, tags=["resources"])
api_router.include_router(ingest.router, tags=["ingest"])
api_router.include_router(chat.router, tags=["chat"])

if get_settings().app_env == "development":
    from api.routers import debug
    api_router.include_router(debug.router)
