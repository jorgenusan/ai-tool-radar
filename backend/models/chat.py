from __future__ import annotations

from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field


class HybridSearchFilters(BaseModel):
    """Filters for hybrid search queries."""

    main_categories: list[str] | None = None
    subcategories: list[str] | None = None
    business_model: str | None = None
    technical_level: str | None = None
    review_status: list[str] | None = None
    resource_type: list[str] | None = None


class HybridSearchItem(BaseModel):
    """Single hybrid search result item."""

    resource_id: UUID
    name: str
    canonical_url: str
    short_description: str
    main_categories: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    review_status: str
    resource_type: str = ""
    confidence_score: float | None = None
    vector_score: float | None = None
    text_score: float | None = None
    hybrid_score: float | None = None


class QueryIntent(str, Enum):
    LISTING = "listing"  # "all papers", "show me all models"
    SEARCH = "search"  # everything else


class QueryPlan(BaseModel):
    """Structured query plan produced by the QueryPlannerProvider."""

    intent: QueryIntent
    semantic_query: str | None = None  # cleaned query for embedding (None for pure listing)
    resource_types: list[str] | None = None
    filters: HybridSearchFilters = Field(default_factory=HybridSearchFilters)
    similarity_threshold: float  # 0.0 for listing, settings value for search


class HybridSearchResult(BaseModel):
    """Hybrid search response returned by search service."""

    items: list[HybridSearchItem] = Field(default_factory=list)
    fallback_used: bool = False
    query_embedding_model: str | None = None


class ChatRequest(BaseModel):
    """Request payload for chat endpoint."""

    query: str
    filters: HybridSearchFilters | None = None
    limit: int = Field(default=10, ge=1, le=20)


class ChatResponse(BaseModel):
    """Response payload for chat endpoint."""

    answer: str
    results: list[HybridSearchItem] = Field(default_factory=list)
    fallback_used: bool = False
