from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, Field

from models.resource import BusinessModel, ResourceType, TechnicalLevel
from models.resource_article import ArticleKind


class ClassificationResult(BaseModel):
    """Structured classification result for an ingested resource."""

    name: str
    normalized_name: str
    resource_type: ResourceType = "tool"
    main_categories: list[str] = Field(default_factory=list)
    subcategories: list[str] = Field(default_factory=list)
    short_description: str
    long_description: str | None = None
    use_cases: list[str] = Field(default_factory=list)
    technical_level: TechnicalLevel | None = None
    business_model: BusinessModel | None = None
    stack_detected: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    github_url: str | None = None
    # Paper-specific metadata
    abstract: str | None = None
    publication_date: date | None = None
    venue: str | None = None
    publisher: str | None = None
    doi: str | None = None
    arxiv_id: str | None = None
    pdf_url: str | None = None
    peer_reviewed: bool | None = None
    # Article-specific metadata
    author_name: str | None = None
    published_at: datetime | None = None
    source_name: str | None = None
    article_kind: ArticleKind | None = None
    reading_time_minutes: int | None = None
    paywalled: bool | None = None
    verbalized_score: float | None = None
    is_duplicate: bool = False
    duplicate_of_name: str | None = None
    is_error_page: bool = False


class ClassificationProviderResult(BaseModel):
    """Classification provider response with execution metadata."""

    result: ClassificationResult
    model_name: str
    prompt_version: str = "v1"
