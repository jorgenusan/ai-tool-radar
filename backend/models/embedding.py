from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ResourceEmbedding(BaseModel):
    """Internal resource embedding row model."""

    id: UUID
    resource_id: UUID
    embedding_model: str
    embedding_dim: int
    embedded_text: str
    embedded_text_hash: str
    source_version: int = 1
    indexed_at: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class ResourceEmbeddingUpsert(BaseModel):
    """Payload for resource_embeddings upsert."""

    resource_id: UUID
    embedding_model: str
    embedding_dim: int
    embedded_text: str
    embedded_text_hash: str
    embedding: list[float] = Field(default_factory=list)
    source_version: int = 1
    indexed_at: datetime | None = None


class EmbeddingUpsertResult(BaseModel):
    """Service result for embedding upsert operations."""

    ok: bool
    embedding_model: str | None = None
    embedded_text_hash: str | None = None
    error_code: str | None = None
    error_message: str | None = None
