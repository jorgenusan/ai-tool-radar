from __future__ import annotations

from supabase import AsyncClient

from db.rpc import match_resources_hybrid
from models.chat import HybridSearchFilters, HybridSearchResult
from providers.embeddings import EmbeddingsProvider


async def search_hybrid(
    db: AsyncClient,
    *,
    query: str,
    embeddings_provider: EmbeddingsProvider,
    filters: HybridSearchFilters | None = None,
    limit: int = 10,
    similarity_threshold: float = 0.4,
) -> HybridSearchResult:
    """Run hybrid search using query embeddings and Supabase RPC.

    If the search returns no results with the given threshold, retries with
    threshold=0.0 and sets fallback_used=True in the response.
    """
    query_embedding = await embeddings_provider.embed_text(query)
    items = await match_resources_hybrid(
        db,
        query_embedding=query_embedding,
        match_count=limit,
        filters=filters,
        query_text=query,
        similarity_threshold=similarity_threshold,
    )
    if items:
        return HybridSearchResult(
            items=items,
            fallback_used=False,
            query_embedding_model=embeddings_provider.model_name,
        )

    # No results with the original threshold — retry without threshold constraint.
    if similarity_threshold > 0.0:
        items = await match_resources_hybrid(
            db,
            query_embedding=query_embedding,
            match_count=limit,
            filters=filters,
            query_text=query,
            similarity_threshold=0.0,
        )

    return HybridSearchResult(
        items=items,
        fallback_used=bool(items),
        query_embedding_model=embeddings_provider.model_name,
    )
