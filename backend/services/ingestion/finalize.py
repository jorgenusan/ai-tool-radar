from __future__ import annotations

from uuid import UUID

from loguru import logger
from supabase import AsyncClient

from crud.ingestion import ingestion as ingestion_crud
from domain.confidence import ConfidenceResult
from models.classification import ClassificationProviderResult
from models.embedding import EmbeddingUpsertResult
from models.ingestion import IngestionStatusUpdate, IngestResponse
from models.resource import Resource


async def finalize_failed(
    db: AsyncClient,
    ingestion_id: UUID,
    *,
    error_code: str,
    error_message: str,
) -> IngestResponse:
    """Mark the ingestion as failed and return the response."""
    updated = await ingestion_crud.update_status(
        db,
        ingestion_id,
        IngestionStatusUpdate(
            status="failed",
            error_code=error_code,
            error_message=error_message,
            llm_model=None,
            prompt_version=None,
            embedding_status="skipped",
        ),
    )
    return IngestResponse(
        ingestion_id=str(updated.id),
        status=updated.status,
        confidence_score=updated.confidence_score,
    )


async def finalize_success(
    db: AsyncClient,
    ingestion_id: UUID,
    *,
    resource_row: Resource,
    confidence: ConfidenceResult,
    classification: ClassificationProviderResult,
    embedding_result: EmbeddingUpsertResult,
) -> IngestResponse:
    """Mark the ingestion as success or partial_failed depending on embedding outcome."""
    final_status = "success" if embedding_result.ok else "partial_failed"
    logger.info(
        "ingestion_finished ingestion_id={} resource_id={} status={}",
        str(ingestion_id),
        str(resource_row.id),
        final_status,
    )
    updated = await ingestion_crud.update_status(
        db,
        ingestion_id,
        IngestionStatusUpdate(
            status=final_status,
            resource_id=resource_row.id,
            confidence_score=confidence.final_score,
            llm_model=classification.model_name,
            prompt_version=classification.prompt_version,
            embedding_model=embedding_result.embedding_model,
            embedding_status="success" if embedding_result.ok else "failed",
            embedding_error_code=embedding_result.error_code,
            embedding_error_message=embedding_result.error_message,
        ),
    )
    return IngestResponse(
        ingestion_id=str(updated.id),
        resource_id=str(resource_row.id),
        status=updated.status,
        confidence_score=confidence.final_score,
    )
