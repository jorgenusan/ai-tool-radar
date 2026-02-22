from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field


class HybridSearchFilters(BaseModel):
    """Filters for hybrid search queries."""

    main_categories: list[str] | None = None
    subcategories: list[str] | None = None
    business_model: str | None = None
    technical_level: str | None = None
    review_status: list[str] | None = None


class HybridSearchItem(BaseModel):
    """Single hybrid search result item."""

    resource_id: UUID
    name: str
    canonical_url: str
    short_description: str
    main_categories: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    review_status: str
    confidence_score: float | None = None
    vector_score: float
    text_score: float
    hybrid_score: float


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
