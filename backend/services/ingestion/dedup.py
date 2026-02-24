from __future__ import annotations

from uuid import UUID

from loguru import logger
from supabase import AsyncClient

from crud.ingestion import ingestion as ingestion_crud
from crud.resource import resource as resource_crud
from crud.resource_source import resource_source as resource_source_crud
from models.ingestion import IngestionStatusUpdate, IngestResponse
from models.resource import ResourceSourceCreate


async def check_canonical_dedup(
    db: AsyncClient,
    *,
    canonical_url: str,
    ingestion_id: UUID,
) -> IngestResponse | None:
    """Return an early IngestResponse if the canonical URL already exists, else None."""
    existing = await resource_crud.get_by_canonical_url(db, canonical_url)
    if not existing:
        return None

    logger.info(
        "ingestion_canonical_duplicate_detected canonical_url={} resource_id={}",
        canonical_url,
        str(existing.id),
    )
    await resource_source_crud.create_if_missing(
        db,
        ResourceSourceCreate(
            resource_id=existing.id,
            source_url=canonical_url,
            source_type="manual",
        ),
    )
    updated = await ingestion_crud.update_status(
        db,
        ingestion_id,
        IngestionStatusUpdate(
            status="success",
            resource_id=existing.id,
            confidence_score=existing.confidence_score,
            embedding_status="skipped",
        ),
    )
    return IngestResponse(
        ingestion_id=str(updated.id),
        resource_id=str(existing.id),
        status=updated.status,
        confidence_score=existing.confidence_score,
    )


async def check_name_dedup(
    db: AsyncClient,
    *,
    canonical_url: str,
    ingestion_id: UUID,
    duplicate_of_name: str,
    confidence_score: float,
    model_name: str | None,
    prompt_version: str | None,
) -> IngestResponse | None:
    """Return an early IngestResponse if a resource with the same name exists, else None."""
    existing = await resource_crud.get_by_normalized_name(db, duplicate_of_name)
    if not existing:
        return None

    logger.info(
        "ingestion_duplicate_detected canonical_url={} resource_id={}",
        canonical_url,
        str(existing.id),
    )
    await resource_source_crud.create_if_missing(
        db,
        ResourceSourceCreate(
            resource_id=existing.id,
            source_url=canonical_url,
            source_type="manual",
        ),
    )
    updated = await ingestion_crud.update_status(
        db,
        ingestion_id,
        IngestionStatusUpdate(
            status="success",
            resource_id=existing.id,
            confidence_score=confidence_score,
            llm_model=model_name,
            prompt_version=prompt_version,
            embedding_status="skipped",
        ),
    )
    return IngestResponse(
        ingestion_id=str(updated.id),
        resource_id=str(existing.id),
        status=updated.status,
        confidence_score=confidence_score,
    )
