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
    if not search_result.items:
        answer = "No matching resources were found."
    else:
        top_names = ", ".join(item.name for item in search_result.items[:3])
        source_hint = "text fallback" if search_result.fallback_used else "hybrid search"
        answer = f"Top matches from {source_hint}: {top_names}."
    return ChatResponse(
        answer=answer,
        results=search_result.items,
        fallback_used=search_result.fallback_used,
    )
