from __future__ import annotations

from loguru import logger
from supabase import AsyncClient

from config import Settings
from crud.ingestion import ingestion as ingestion_crud
from crud.resource import resource as resource_crud
from crud.resource_source import resource_source as resource_source_crud
from domain.confidence import ConfidenceResult, compute_confidence
from models.embedding import EmbeddingUpsertResult
from models.ingestion import (
    IngestionCreate,
    IngestionStatusUpdate,
    IngestRequest,
    IngestResponse,
)
from models.resource import ResourceCreate, ResourceSourceCreate
from providers.classifier_agent import ClassifierAgentProvider
from providers.embeddings import EmbeddingsProvider
from providers.jina import JinaProvider
from providers.og_fallback import OGFallbackProvider
from services.classification_service import classify_resource
from services.embedding_service import upsert_resource_embedding
from utils.normalizer import canonicalize_url


async def run_ingestion(
    db: AsyncClient,
    *,
    request: IngestRequest,
    settings: Settings,
    jina_provider: JinaProvider | None = None,
    og_fallback_provider: OGFallbackProvider | None = None,
    classifier_provider: ClassifierAgentProvider | None = None,
    embeddings_provider: EmbeddingsProvider | None = None,
) -> IngestResponse:
    """Execute the ingestion pipeline for a URL.

    Args:
        db: Supabase async client.
        request: Ingestion request payload.
        settings: Application settings.
        jina_provider: Optional scraping provider override.
        og_fallback_provider: Optional OG fallback provider override.
        classifier_provider: Optional classifier provider override.
        embeddings_provider: Optional embeddings provider override.

    Returns:
        Ingestion response with final status and identifiers.
    """
    canonical_url, domain = canonicalize_url(request.url)
    logger.info("ingestion_started url={} canonical_url={}", request.url, canonical_url)
    ingestion_row = await ingestion_crud.create(
        db,
        IngestionCreate(input_url=request.url, status="partial"),
    )

    effective_jina = jina_provider or JinaProvider(settings)
    effective_og = og_fallback_provider or OGFallbackProvider(settings)
    effective_classifier = classifier_provider or ClassifierAgentProvider(settings)
    effective_embeddings = embeddings_provider or EmbeddingsProvider(settings)

    # Cheap exact-match dedup before any external provider calls.
    existing_resource = await resource_crud.get_by_canonical_url(db, canonical_url)
    if existing_resource:
        logger.info(
            "ingestion_canonical_duplicate_detected canonical_url={} resource_id={}",
            canonical_url,
            str(existing_resource.id),
        )
        await resource_source_crud.create_if_missing(
            db,
            ResourceSourceCreate(
                resource_id=existing_resource.id,
                source_url=canonical_url,
                source_type="manual",
            ),
        )
        success = await ingestion_crud.update_status(
            db,
            ingestion_row.id,
            IngestionStatusUpdate(
                status="success",
                resource_id=existing_resource.id,
                confidence_score=existing_resource.confidence_score,
                embedding_status="skipped",
            ),
        )
        return IngestResponse(
            ingestion_id=str(success.id),
            resource_id=str(existing_resource.id),
            status=success.status,
            confidence_score=existing_resource.confidence_score,
        )

    content = ""
    used_jina = False
    try:
        content = await effective_jina.fetch_markdown(canonical_url)
        used_jina = True
    except Exception:
        try:
            content = await effective_og.fetch_metadata_text(canonical_url)
        except Exception as exc:
            logger.warning(
                "ingestion_scrape_failed canonical_url={} error={}",
                canonical_url,
                str(exc),
            )
            failed = await ingestion_crud.update_status(
                db,
                ingestion_row.id,
                IngestionStatusUpdate(
                    status="failed",
                    error_code="scrape_failed",
                    error_message=str(exc),
                    llm_model=None,
                    prompt_version=None,
                    embedding_status="skipped",
                ),
            )
            return IngestResponse(
                ingestion_id=str(failed.id),
                status=failed.status,
                confidence_score=failed.confidence_score,
            )

    existing_names = await resource_crud.get_normalized_names(db)
    classification = await classify_resource(
        url=canonical_url,
        content=content,
        existing_names=existing_names,
        provider=effective_classifier,
    )
    result = classification.result
    confidence: ConfidenceResult = compute_confidence(
        result=result,
        content=content,
        used_jina=used_jina,
    )
    logger.info(
        "confidence_computed method={} final={} det={} verbalized={}",
        confidence.method,
        confidence.final_score,
        confidence.signals.deterministic_score,
        confidence.signals.verbalized_score,
    )

    if result.is_duplicate and result.duplicate_of_name:
        existing_resource = await resource_crud.get_by_normalized_name(db, result.duplicate_of_name)
        if existing_resource:
            logger.info(
                "ingestion_duplicate_detected canonical_url={} resource_id={}",
                canonical_url,
                str(existing_resource.id),
            )
            await resource_source_crud.create_if_missing(
                db,
                ResourceSourceCreate(
                    resource_id=existing_resource.id,
                    source_url=canonical_url,
                    source_type="manual",
                ),
            )
            success = await ingestion_crud.update_status(
                db,
                ingestion_row.id,
                IngestionStatusUpdate(
                    status="success",
                    resource_id=existing_resource.id,
                    confidence_score=confidence.final_score,
                    llm_model=classification.model_name,
                    prompt_version=classification.prompt_version,
                    embedding_status="skipped",
                ),
            )
            return IngestResponse(
                ingestion_id=str(success.id),
                resource_id=str(existing_resource.id),
                status=success.status,
                confidence_score=confidence.final_score,
            )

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

    embedding_result: EmbeddingUpsertResult = await upsert_resource_embedding(
        db,
        resource=resource_row,
        embeddings_provider=effective_embeddings,
    )
    final_status = "success" if embedding_result.ok else "partial_failed"
    logger.info(
        "ingestion_finished ingestion_id={} resource_id={} status={}",
        str(ingestion_row.id),
        str(resource_row.id),
        final_status,
    )
    updated_ingestion = await ingestion_crud.update_status(
        db,
        ingestion_row.id,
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
        ingestion_id=str(updated_ingestion.id),
        resource_id=str(resource_row.id),
        status=updated_ingestion.status,
        confidence_score=confidence.final_score,
    )
