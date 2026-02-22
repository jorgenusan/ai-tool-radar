from fastapi import APIRouter
from fastapi import Depends
from supabase import AsyncClient

from app.config import Settings, get_settings
from app.db.client import get_db
from app.models.chat import ChatRequest, ChatResponse
from app.providers.embeddings import EmbeddingsProvider
from app.services.chat_service import run_chat

router = APIRouter(prefix="/chat")


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: AsyncClient = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ChatResponse:
    """Handle chat requests using baseline hybrid search."""
    provider = EmbeddingsProvider(settings)
    return await run_chat(db, request=request, embeddings_provider=provider)
