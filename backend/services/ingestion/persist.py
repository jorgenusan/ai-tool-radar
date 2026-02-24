from __future__ import annotations

from uuid import UUID

from supabase import AsyncClient

from config import Settings
from crud.resource_article import resource_article as resource_article_crud
from crud.resource_paper import resource_paper as resource_paper_crud
from crud.resource import resource as resource_crud
from crud.resource_source import resource_source as resource_source_crud
from domain.confidence import ConfidenceResult
from models.classification import ClassificationProviderResult, ClassificationResult
from models.resource import Resource, ResourceCreate, ResourceSourceCreate
from models.resource_article import ResourceArticleUpsert
from models.resource_paper import ResourcePaperUpsert


def _normalize_identifier(value: str | None) -> str | None:
    """Normalize external identifiers like DOI/arXiv for stable storage and dedup."""
    if value is None:
        return None
    normalized = value.strip().lower()
    return normalized or None


async def _upsert_type_specific_metadata(
    db: AsyncClient,
    *,
    resource_id: UUID,
    result: ClassificationResult,
) -> None:
    """Persist type-specific metadata in specialized tables when applicable."""
    if result.resource_type == "paper":
        await resource_paper_crud.upsert_by_resource_id(
            db,
            ResourcePaperUpsert(
                resource_id=resource_id,
                abstract=result.abstract,
                publication_date=result.publication_date,
                venue=result.venue,
                publisher=result.publisher,
                doi=_normalize_identifier(result.doi),
                arxiv_id=_normalize_identifier(result.arxiv_id),
                pdf_url=result.pdf_url,
                peer_reviewed=result.peer_reviewed,
            ),
        )
        return

    if result.resource_type == "article":
        await resource_article_crud.upsert_by_resource_id(
            db,
            ResourceArticleUpsert(
                resource_id=resource_id,
                author_name=result.author_name,
                published_at=result.published_at,
                source_name=result.source_name,
                article_kind=result.article_kind,
                reading_time_minutes=result.reading_time_minutes,
                paywalled=result.paywalled,
            ),
        )
        return


def _build_type_specific_payload(result: ClassificationResult) -> dict | None:
    """Build the type-specific metadata payload mirrored into Resource.type_specific."""
    if result.resource_type == "paper":
        payload = {
            "abstract": result.abstract,
            "publication_date": result.publication_date,
            "venue": result.venue,
            "publisher": result.publisher,
            "doi": _normalize_identifier(result.doi),
            "arxiv_id": _normalize_identifier(result.arxiv_id),
            "pdf_url": result.pdf_url,
            "peer_reviewed": result.peer_reviewed,
        }
        payload = {key: value for key, value in payload.items() if value is not None}
        return payload or None

    if result.resource_type == "article":
        payload = {
            "author_name": result.author_name,
            "published_at": result.published_at,
            "source_name": result.source_name,
            "article_kind": result.article_kind,
            "reading_time_minutes": result.reading_time_minutes,
            "paywalled": result.paywalled,
        }
        payload = {key: value for key, value in payload.items() if value is not None}
        return payload or None

    return None


async def upsert_resource_and_source(
    db: AsyncClient,
    *,
    canonical_url: str,
    domain: str,
    result: ClassificationResult,
    confidence: ConfidenceResult,
    classification: ClassificationProviderResult,
    settings: Settings,
) -> Resource:
    """Upsert the base resource, type-specific metadata, and primary source URL."""
    resource_row = await resource_crud.upsert(
        db,
        ResourceCreate(
            name=result.name,
            normalized_name=result.normalized_name,
            canonical_url=canonical_url,
            domain=domain,
            resource_type=result.resource_type,
            main_categories=result.main_categories or ["productivity"],
            subcategories=result.subcategories,
            short_description=result.short_description,
            long_description=result.long_description,
            use_cases=result.use_cases,
            technical_level=result.technical_level,
            business_model=result.business_model,
            stack_detected=result.stack_detected,
            tags=result.tags,
            github_url=result.github_url,
            confidence_score=confidence.final_score,
            needs_review=confidence.final_score < settings.ingestion_confidence_threshold,
            review_status=(
                "pending_review"
                if confidence.final_score < settings.ingestion_confidence_threshold
                else "auto_published"
            ),
            llm_model=classification.model_name,
            prompt_version=classification.prompt_version,
        ),
    )
    await _upsert_type_specific_metadata(db, resource_id=resource_row.id, result=result)
    await resource_source_crud.create_if_missing(
        db,
        ResourceSourceCreate(
            resource_id=resource_row.id,
            source_url=canonical_url,
            source_type="manual",
            is_primary=True,
        ),
    )
    type_specific = _build_type_specific_payload(result)
    if type_specific is None:
        return resource_row
    return resource_row.model_copy(update={"type_specific": type_specific})
