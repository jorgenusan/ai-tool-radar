from __future__ import annotations

import logging

from supabase import AsyncClient

from config import Settings
from crud.resource import resource as crud_resource
from exceptions import ProviderError
from models.chat import (
    ChatRequest,
    ChatResponse,
    HybridSearchFilters,
    HybridSearchResult,
    QueryIntent,
)
from providers.chat_agent import ChatAgentProvider
from providers.embeddings import EmbeddingsProvider
from providers.query_planner import QueryPlannerProvider
from services.search_service import search_hybrid

logger = logging.getLogger(__name__)


def _merge_filters(
    request_filters: HybridSearchFilters | None,
    plan_resource_types: list[str] | None,
) -> HybridSearchFilters:
    """Build effective filters: start from request (UI) filters, add plan resource_types.

    UI filters are authoritative for all fields including resource_type.
    plan_resource_types only fills in when the user has not explicitly filtered by type.
    """
    base = request_filters.model_copy() if request_filters else HybridSearchFilters()
    if plan_resource_types and not base.resource_type:
        base.resource_type = plan_resource_types
    return base


async def run_chat(
    db: AsyncClient,
    *,
    request: ChatRequest,
    settings: Settings,
    embeddings_provider: EmbeddingsProvider,
    chat_provider: ChatAgentProvider,
    query_planner: QueryPlannerProvider,
) -> ChatResponse:
    """Execute agentic chat flow: plan query intent, then search or list accordingly.

    Falls back to direct hybrid search if the query planner fails, preserving
    pre-planner availability guarantees.
    """
    # --- Query planning (with fallback) ---
    try:
        plan = await query_planner.plan(request.query)
    except ProviderError:
        logger.warning("Query planner failed; falling back to direct search", exc_info=True)
        search_result = await search_hybrid(
            db,
            query=request.query,
            embeddings_provider=embeddings_provider,
            filters=request.filters,
            limit=request.limit,
            similarity_threshold=settings.chat_similarity_threshold,
        )
        answer = await chat_provider.generate_answer(
            query=request.query,
            results=search_result.items,
        )
        return ChatResponse(
            answer=answer,
            results=search_result.items,
            fallback_used=True,
        )

    # --- Execute plan ---
    # LISTING requires explicit resource_types; otherwise fall through to SEARCH
    # to avoid silently returning all resources.
    if plan.intent == QueryIntent.LISTING and plan.resource_types:
        items = await crud_resource.list_by_type(
            db,
            resource_types=plan.resource_types,
            limit=request.limit,
        )
        search_result = HybridSearchResult(items=items)
    else:
        effective_query = plan.semantic_query or request.query
        effective_filters = _merge_filters(request.filters, plan.resource_types)
        # Use plan threshold for SEARCH intent; fall back to config default when a
        # LISTING plan degraded here (plan.similarity_threshold would be 0.0).
        threshold = (
            plan.similarity_threshold
            if plan.intent == QueryIntent.SEARCH
            else settings.chat_similarity_threshold
        )
        search_result = await search_hybrid(
            db,
            query=effective_query,
            embeddings_provider=embeddings_provider,
            filters=effective_filters,
            limit=request.limit,
            similarity_threshold=threshold,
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
