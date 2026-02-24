from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ResourceArticle(BaseModel):
    """Article-specific metadata linked 1:1 to a resource."""

    resource_id: UUID
    author_name: str | None = None
    published_at: datetime | None = None
    source_name: str | None = None
    article_kind: str | None = None
    reading_time_minutes: int | None = None
    paywalled: bool | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class ResourceArticleUpsert(BaseModel):
    """Payload for resource_articles upsert by resource_id."""

    resource_id: UUID
    author_name: str | None = None
    published_at: datetime | None = None
    source_name: str | None = None
    article_kind: str | None = None
    reading_time_minutes: int | None = None
    paywalled: bool | None = None


class ResourceArticleUpdate(BaseModel):
    """Patch payload for resource_articles updates."""

    author_name: str | None = None
    published_at: datetime | None = None
    source_name: str | None = None
    article_kind: str | None = None
    reading_time_minutes: int | None = None
    paywalled: bool | None = None
