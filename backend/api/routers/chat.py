from typing import Any

from fastapi import APIRouter, Depends

from backend.db.client import get_db
from backend.dependencies import get_chat_agent_provider, get_embeddings_provider
from backend.models.chat import ChatRequest, ChatResponse
from backend.providers.chat_agent import ChatAgentProvider
from backend.providers.embeddings import EmbeddingsProvider
from backend.services.chat_service import run_chat

router = APIRouter(prefix="/chat")


@router.post("", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    db: Any = Depends(get_db),
    embeddings_provider: EmbeddingsProvider = Depends(get_embeddings_provider),
    chat_provider: ChatAgentProvider = Depends(get_chat_agent_provider),
) -> ChatResponse:
    """Handle chat requests using hybrid search and an LLM chat provider."""
    return await run_chat(
        db,
        request=payload,
        embeddings_provider=embeddings_provider,
        chat_provider=chat_provider,
    )
