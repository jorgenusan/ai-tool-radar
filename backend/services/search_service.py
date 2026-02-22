from __future__ import annotations

from supabase import AsyncClient

from backend.db.rpc import match_resources_hybrid
from backend.models.chat import HybridSearchFilters, HybridSearchResult
from backend.providers.embeddings import EmbeddingsProvider


async def search_hybrid(
    db: AsyncClient,
    *,
    query: str,
    embeddings_provider: EmbeddingsProvider,
    filters: HybridSearchFilters | None = None,
    limit: int = 10,
) -> HybridSearchResult:
    """Run hybrid search using query embeddings and Supabase RPC."""
    try:
        query_embedding = await embeddings_provider.embed_text(query)
        items = await match_resources_hybrid(
            db,
            query_embedding=query_embedding,
            match_count=limit,
            filters=filters,
            query_text=query,
        )
        return HybridSearchResult(
            items=items,
            fallback_used=False,
            query_embedding_model=embeddings_provider.model_name,
        )
    except Exception:
        return HybridSearchResult(
            items=[],
            fallback_used=True,
            query_embedding_model=embeddings_provider.model_name,
        )

