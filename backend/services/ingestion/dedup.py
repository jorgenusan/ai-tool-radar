from __future__ import annotations

from uuid import UUID

from loguru import logger
from supabase import AsyncClient

from crud.ingestion import ingestion as ingestion_crud
from crud.resource_paper import resource_paper as resource_paper_crud
from crud.resource import resource as resource_crud
from crud.resource_source import resource_source as resource_source_crud
from models.classification import ClassificationProviderResult, ClassificationResult
from models.ingestion import IngestionStatusUpdate, IngestResponse
from models.resource import ResourceSourceCreate


def _normalize_identifier(value: str | None) -> str | None:
    """Normalize identifiers like DOI/arXiv IDs for stable dedup matching."""
    if value is None:
        return None
    normalized = value.strip().lower()
    return normalized or None


async def _finalize_existing_duplicate(
    db: AsyncClient,
    *,
    existing_resource_id: UUID,
    existing_confidence_score: float | None,
    canonical_url: str,
    ingestion_id: UUID,
    confidence_score: float | None = None,
    model_name: str | None = None,
    prompt_version: str | None = None,
    log_key: str,
) -> IngestResponse:
    """Link source to an existing resource and finalize ingestion as deduplicated success."""
    logger.info("{} canonical_url={} resource_id={}", log_key, canonical_url, str(existing_resource_id))
    await resource_source_crud.create_if_missing(
        db,
        ResourceSourceCreate(
            resource_id=existing_resource_id,
            source_url=canonical_url,
            source_type="manual",
        ),
    )
    updated = await ingestion_crud.update_status(
        db,
        ingestion_id,
        IngestionStatusUpdate(
            status="success",
            resource_id=existing_resource_id,
            confidence_score=confidence_score if confidence_score is not None else existing_confidence_score,
            llm_model=model_name,
            prompt_version=prompt_version,
            embedding_status="skipped",
        ),
    )
    return IngestResponse(
        ingestion_id=str(updated.id),
        resource_id=str(existing_resource_id),
        status=updated.status,
        confidence_score=(
            confidence_score if confidence_score is not None else existing_confidence_score
        ),
    )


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

    return await _finalize_existing_duplicate(
        db,
        existing_resource_id=existing.id,
        existing_confidence_score=existing.confidence_score,
        canonical_url=canonical_url,
        ingestion_id=ingestion_id,
        log_key="ingestion_canonical_duplicate_detected",
    )


async def check_paper_identifier_dedup(
    db: AsyncClient,
    *,
    canonical_url: str,
    ingestion_id: UUID,
    result: ClassificationResult,
    confidence_score: float,
    classification: ClassificationProviderResult,
) -> IngestResponse | None:
    """Return early if a paper matches an existing DOI/arXiv identifier."""
    if result.resource_type != "paper":
        return None

    doi = _normalize_identifier(result.doi)
    arxiv_id = _normalize_identifier(result.arxiv_id)
    if not doi and not arxiv_id:
        return None

    paper_row = None
    if doi:
        paper_row = await resource_paper_crud.get_by_doi(db, doi)
    if paper_row is None and arxiv_id:
        paper_row = await resource_paper_crud.get_by_arxiv_id(db, arxiv_id)
    if paper_row is None:
        return None

    existing = await resource_crud.get(db, paper_row.resource_id)
    if existing is None:
        return None

    return await _finalize_existing_duplicate(
        db,
        existing_resource_id=existing.id,
        existing_confidence_score=existing.confidence_score,
        canonical_url=canonical_url,
        ingestion_id=ingestion_id,
        confidence_score=confidence_score,
        model_name=classification.model_name,
        prompt_version=classification.prompt_version,
        log_key="ingestion_paper_identifier_duplicate_detected",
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

    return await _finalize_existing_duplicate(
        db,
        existing_resource_id=existing.id,
        existing_confidence_score=existing.confidence_score,
        canonical_url=canonical_url,
        ingestion_id=ingestion_id,
        confidence_score=confidence_score,
        model_name=model_name,
        prompt_version=prompt_version,
        log_key="ingestion_duplicate_detected",
    )
