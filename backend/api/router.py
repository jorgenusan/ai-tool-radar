from fastapi import APIRouter

from backend.api.routers import chat, health, ingest, resources

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(resources.router, tags=["resources"])
api_router.include_router(ingest.router, tags=["ingest"])
api_router.include_router(chat.router, tags=["chat"])
