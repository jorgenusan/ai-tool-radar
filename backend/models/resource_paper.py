from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel


class ResourcePaper(BaseModel):
    """Paper-specific metadata linked 1:1 to a resource."""

    resource_id: UUID
    abstract: str | None = None
    publication_date: date | None = None
    venue: str | None = None
    publisher: str | None = None
    doi: str | None = None
    arxiv_id: str | None = None
    pdf_url: str | None = None
    peer_reviewed: bool | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class ResourcePaperUpsert(BaseModel):
    """Payload for resource_papers upsert by resource_id."""

    resource_id: UUID
    abstract: str | None = None
    publication_date: date | None = None
    venue: str | None = None
    publisher: str | None = None
    doi: str | None = None
    arxiv_id: str | None = None
    pdf_url: str | None = None
    peer_reviewed: bool | None = None


class ResourcePaperUpdate(BaseModel):
    """Patch payload for resource_papers updates."""

    abstract: str | None = None
    publication_date: date | None = None
    venue: str | None = None
    publisher: str | None = None
    doi: str | None = None
    arxiv_id: str | None = None
    pdf_url: str | None = None
    peer_reviewed: bool | None = None
