from __future__ import annotations

from supabase import AsyncClient

from config import Settings
from crud.resource import resource as resource_crud
from crud.resource_source import resource_source as resource_source_crud
from domain.confidence import ConfidenceResult
from models.classification import ClassificationProviderResult, ClassificationResult
from models.resource import Resource, ResourceCreate, ResourceSourceCreate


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
    """Upsert the resource record and link its primary source URL."""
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
    await resource_source_crud.create_if_missing(
        db,
        ResourceSourceCreate(
            resource_id=resource_row.id,
            source_url=canonical_url,
            source_type="manual",
            is_primary=True,
        ),
    )
    return resource_row
