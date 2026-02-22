from __future__ import annotations

from supabase import AsyncClient

from backend.models.chat import ChatRequest, ChatResponse
from backend.providers.embeddings import EmbeddingsProvider
from backend.services.search_service import search_hybrid


async def run_chat(
    db: AsyncClient,
    *,
    request: ChatRequest,
    embeddings_provider: EmbeddingsProvider,
) -> ChatResponse:
    """Execute the baseline chat flow using hybrid search."""
    search_result = await search_hybrid(
        db,
        query=request.query,
        embeddings_provider=embeddings_provider,
        filters=request.filters,
        limit=request.limit,
    )
    answer = (
        "No matching resources were found."
        if not search_result.items
        else f"Found {len(search_result.items)} matching resources."
    )
    return ChatResponse(
        answer=answer,
        results=search_result.items,
        fallback_used=search_result.fallback_used,
    )
