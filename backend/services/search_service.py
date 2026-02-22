from __future__ import annotations

from loguru import logger
from supabase import AsyncClient

from backend.crud.resource import resource as resource_crud
from backend.db.rpc import match_resources_hybrid
from backend.models.chat import HybridSearchFilters, HybridSearchItem, HybridSearchResult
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
        logger.warning("hybrid_search_fallback_text_only query={}", query[:120])
        main_category = filters.main_categories[0] if filters and filters.main_categories else None
        business_model = filters.business_model if filters else None
        technical_level = filters.technical_level if filters else None
        fallback_resources, _ = await resource_crud.get_multi(
            db,
            main_category=main_category,
            business_model=business_model,
            technical_level=technical_level,
            q=query,
            offset=0,
            limit=limit,
        )
        items = [
            HybridSearchItem(
                resource_id=resource.id,
                name=resource.name,
                canonical_url=resource.canonical_url,
                short_description=resource.short_description,
                main_categories=resource.main_categories,
                tags=resource.tags,
                review_status=resource.review_status,
                confidence_score=resource.confidence_score,
                vector_score=0.0,
                text_score=0.0,
                hybrid_score=0.0,
            )
            for resource in fallback_resources
        ]
        return HybridSearchResult(
            items=items,
            fallback_used=True,
            query_embedding_model=embeddings_provider.model_name,
        )
