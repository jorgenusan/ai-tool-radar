from fastapi import APIRouter
from fastapi import Depends
from supabase import AsyncClient

from backend.config import Settings, get_settings
from backend.db.client import get_db
from backend.models.chat import ChatRequest, ChatResponse
from backend.providers.embeddings import EmbeddingsProvider
from backend.services.chat_service import run_chat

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
