from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, Field

ArticleKind = Literal[
    "blog_post",
    "tutorial",
    "analysis",
    "news_analysis",
    "opinion",
    "documentation_article",
]

ReadingTimeMinutes = Annotated[int, Field(gt=0)]


class ResourceArticle(BaseModel):
    """Article-specific metadata linked 1:1 to a resource."""

    resource_id: UUID
    author_name: str | None = None
    published_at: datetime | None = None
    source_name: str | None = None
    article_kind: ArticleKind | None = None
    reading_time_minutes: ReadingTimeMinutes | None = None
    paywalled: bool | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class ResourceArticleUpsert(BaseModel):
    """Payload for resource_articles upsert by resource_id."""

    resource_id: UUID
    author_name: str | None = None
    published_at: datetime | None = None
    source_name: str | None = None
    article_kind: ArticleKind | None = None
    reading_time_minutes: ReadingTimeMinutes | None = None
    paywalled: bool | None = None


class ResourceArticleUpdate(BaseModel):
    """Patch payload for resource_articles updates."""

    author_name: str | None = None
    published_at: datetime | None = None
    source_name: str | None = None
    article_kind: ArticleKind | None = None
    reading_time_minutes: ReadingTimeMinutes | None = None
    paywalled: bool | None = None
