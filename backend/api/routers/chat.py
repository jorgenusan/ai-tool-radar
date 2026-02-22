from typing import Any

from fastapi import APIRouter, Depends

from backend.config import get_settings
from backend.db.client import get_db
from backend.models.chat import ChatRequest, ChatResponse
from backend.providers.embeddings import EmbeddingsProvider
from backend.services.chat_service import run_chat

router = APIRouter(prefix="/chat")


@router.post("", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    db: Any = Depends(get_db),
) -> ChatResponse:
    """Handle chat requests using baseline hybrid search."""
    settings = get_settings()
    provider = EmbeddingsProvider(settings)
    return await run_chat(db, request=payload, embeddings_provider=provider)
