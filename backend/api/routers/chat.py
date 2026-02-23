from typing import Any

from fastapi import APIRouter, Depends

from backend.config import get_settings
from backend.db.client import get_db
from backend.models.chat import ChatRequest, ChatResponse
from backend.providers.chat_agent import ChatAgentProvider
from backend.providers.embeddings import EmbeddingsProvider
from backend.services.chat_service import run_chat

router = APIRouter(prefix="/chat")


@router.post("", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    db: Any = Depends(get_db),
) -> ChatResponse:
    """Handle chat requests using hybrid search and an LLM chat provider."""
    settings = get_settings()
    embeddings_provider = EmbeddingsProvider(settings)
    chat_provider = ChatAgentProvider(settings)
    return await run_chat(
        db,
        request=payload,
        embeddings_provider=embeddings_provider,
        chat_provider=chat_provider,
    )
