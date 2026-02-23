from __future__ import annotations

from supabase import AsyncClient

from backend.models.chat import ChatRequest, ChatResponse
from backend.providers.chat_agent import ChatAgentProvider
from backend.providers.embeddings import EmbeddingsProvider
from backend.services.search_service import search_hybrid


async def run_chat(
    db: AsyncClient,
    *,
    request: ChatRequest,
    embeddings_provider: EmbeddingsProvider,
    chat_provider: ChatAgentProvider,
) -> ChatResponse:
    """Execute grounded chat flow using hybrid search plus LLM answer generation."""
    search_result = await search_hybrid(
        db,
        query=request.query,
        embeddings_provider=embeddings_provider,
        filters=request.filters,
        limit=request.limit,
    )
    answer = await chat_provider.generate_answer(
        query=request.query,
        results=search_result.items,
    )
    return ChatResponse(
        answer=answer,
        results=search_result.items,
        fallback_used=search_result.fallback_used,
    )
