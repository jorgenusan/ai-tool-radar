from typing import Any

from fastapi import APIRouter, Depends

from db.client import get_db
from dependencies import get_chat_agent_provider, get_embeddings_provider
from models.chat import ChatRequest, ChatResponse
from providers.chat_agent import ChatAgentProvider
from providers.embeddings import EmbeddingsProvider
from services.chat_service import run_chat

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
