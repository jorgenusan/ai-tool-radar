from __future__ import annotations

from typing import Any

from supabase import AsyncClient

from models.chat import HybridSearchFilters, HybridSearchItem


async def match_resources_hybrid(
    db: AsyncClient,
    *,
    query_embedding: list[float],
    match_count: int = 10,
    filters: HybridSearchFilters | None = None,
    query_text: str | None = None,
    similarity_threshold: float = 0.4,
) -> list[HybridSearchItem]:
    """Call the hybrid search RPC and map results to internal models."""
    effective_filters = filters or HybridSearchFilters()
    payload: dict[str, Any] = {
        "query_embedding": query_embedding,
        "match_count": match_count,
        "filter_main_categories": effective_filters.main_categories,
        "filter_subcategories": effective_filters.subcategories,
        "filter_business_model": effective_filters.business_model,
        "filter_technical_level": effective_filters.technical_level,
        "filter_review_status": effective_filters.review_status,
        "filter_resource_type": effective_filters.resource_type,
        "query_text": query_text,
        "similarity_threshold": similarity_threshold,
    }
    response = await db.rpc("match_resources_hybrid", payload).execute()
    return [HybridSearchItem(**row) for row in (response.data or [])]
