from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class Ingestion(BaseModel):
    """Internal ingestion model."""

    id: UUID
    input_url: str
    resource_id: UUID | None = None
    status: str
    error_code: str | None = None
    error_message: str | None = None
    confidence_score: float | None = None
    llm_model: str | None = None
    prompt_version: str | None = None
    embedding_model: str | None = None
    embedding_status: str | None = None
    embedding_error_code: str | None = None
    embedding_error_message: str | None = None
    latency_ms: int | None = None
    token_input: int | None = None
    token_output: int | None = None
    cost_usd: float | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    created_at: datetime | None = None


class IngestionCreate(BaseModel):
    """Payload for ingestion creation."""

    input_url: str
    status: str = "partial"


class IngestionStatusUpdate(BaseModel):
    """Payload for ingestion status updates."""

    status: str
    resource_id: UUID | None = None
    confidence_score: float | None = None
    llm_model: str | None = None
    prompt_version: str | None = None
    error_code: str | None = None
    error_message: str | None = None
    embedding_model: str | None = None
    embedding_status: str | None = None
    embedding_error_code: str | None = None
    embedding_error_message: str | None = None
    finished_at: datetime | None = None


class IngestRequest(BaseModel):
    """Request payload for ingestion endpoint."""

    url: str


class IngestResponse(BaseModel):
    """Response payload for ingestion endpoint."""

    ingestion_id: str
    resource_id: str | None = None
    status: str
    confidence_score: float | None = None
