from __future__ import annotations

import json
from typing import Any, AsyncGenerator

from loguru import logger
from supabase import AsyncClient

from config import Settings
from crud.ingestion import ingestion as ingestion_crud
from crud.resource import resource as resource_crud
from domain.confidence import compute_confidence
from models.embedding import EmbeddingUpsertResult
from models.ingestion import IngestionCreate, IngestRequest
from providers.classifier_agent import ClassifierAgentProvider
from providers.embeddings import EmbeddingsProvider
from providers.jina import JinaProvider
from providers.og_fallback import OGFallbackProvider
from services.classification_service import classify_resource
from services.embedding_service import upsert_resource_embedding
from services.ingestion.dedup import (
    check_canonical_dedup,
    check_name_dedup,
    check_paper_identifier_dedup,
)
from services.ingestion.finalize import finalize_failed, finalize_success
from services.ingestion.persist import upsert_resource_and_source
from utils.normalizer import canonicalize_url


def _emit(step: str, detail: str = "", data: Any = None) -> str:
    return f"data: {json.dumps({'step': step, 'detail': detail, 'data': data})}\n\n"


async def run_ingestion(
    db: AsyncClient,
    *,
    request: IngestRequest,
    settings: Settings,
    jina_provider: JinaProvider | None = None,
    og_fallback_provider: OGFallbackProvider | None = None,
    classifier_provider: ClassifierAgentProvider | None = None,
    embeddings_provider: EmbeddingsProvider | None = None,
) -> AsyncGenerator[str, None]:
    """Execute the ingestion pipeline for a URL, yielding SSE progress events."""
    effective_jina = jina_provider or JinaProvider(settings)
    effective_og = og_fallback_provider or OGFallbackProvider(settings)
    effective_classifier = classifier_provider or ClassifierAgentProvider(settings)
    effective_embeddings = embeddings_provider or EmbeddingsProvider(settings)

    yield _emit("INITIALIZING", "CANONICALIZING_URL")
    canonical_url, domain = canonicalize_url(request.url)
    logger.info("ingestion_started url={} canonical_url={}", request.url, canonical_url)
    ingestion_row = await ingestion_crud.create(
        db,
        IngestionCreate(input_url=request.url, status="partial"),
    )

    yield _emit("DEDUP_CHECK", "CHECKING_EXISTING_RECORDS")
    if response := await check_canonical_dedup(db, canonical_url=canonical_url, ingestion_id=ingestion_row.id):
        yield _emit("COMPLETED", "RESOURCE_ALREADY_EXISTS", response.model_dump())
        return

    yield _emit("FETCHING", f"EXTRACTING_CONTENT_FROM_{domain.upper()}")
    try:
        try:
            content, used_jina = await effective_jina.fetch_markdown(canonical_url), True
        except Exception:
            content, used_jina = await effective_og.fetch_metadata_text(canonical_url), False
    except Exception as exc:
        logger.warning("ingestion_scrape_failed canonical_url={} error={}", canonical_url, str(exc))
        await finalize_failed(db, ingestion_row.id, error_code="scrape_failed", error_message=str(exc))
        yield _emit("FAILED", "SCRAPE_FAILED")
        return

    yield _emit("CLASSIFYING", "ANALYZING_WITH_AI_AGENT")
    existing_names = await resource_crud.get_normalized_names(db)
    try:
        classification = await classify_resource(
            url=canonical_url,
            content=content,
            existing_names=existing_names,
            provider=effective_classifier,
        )
    except Exception as exc:
        logger.warning("ingestion_classification_failed canonical_url={} error={}", canonical_url, str(exc))
        await finalize_failed(db, ingestion_row.id, error_code="classification_failed", error_message=str(exc))
        yield _emit("FAILED", "CLASSIFICATION_FAILED")
        return

    result = classification.result

    if result.is_error_page:
        logger.warning("ingestion_error_page canonical_url={}", canonical_url)
        await finalize_failed(
            db, ingestion_row.id, error_code="error_page", error_message="URL resolved to an error page"
        )
        yield _emit("FAILED", "ERROR_PAGE")
        return

    confidence = compute_confidence(result=result, content=content, used_jina=used_jina)
    logger.info(
        "confidence_computed method={} final={} det={} verbalized={}",
        confidence.method,
        confidence.final_score,
        confidence.signals.deterministic_score,
        confidence.signals.verbalized_score,
    )

    if response := await check_paper_identifier_dedup(
        db,
        canonical_url=canonical_url,
        ingestion_id=ingestion_row.id,
        result=result,
        confidence_score=confidence.final_score,
        classification=classification,
    ):
        yield _emit("COMPLETED", "RESOURCE_ALREADY_EXISTS", response.model_dump())
        return

    if result.is_duplicate and result.duplicate_of_name:
        if response := await check_name_dedup(
            db,
            canonical_url=canonical_url,
            ingestion_id=ingestion_row.id,
            duplicate_of_name=result.duplicate_of_name,
            confidence_score=confidence.final_score,
            model_name=classification.model_name,
            prompt_version=classification.prompt_version,
        ):
            yield _emit("COMPLETED", "RESOURCE_ALREADY_EXISTS", response.model_dump())
            return

    yield _emit("PERSISTING", f"SAVING_{result.resource_type.upper()}_TO_DATABASE")
    try:
        resource_row = await upsert_resource_and_source(
            db,
            canonical_url=canonical_url,
            domain=domain,
            result=result,
            confidence=confidence,
            classification=classification,
            settings=settings,
        )
    except Exception as exc:
        logger.warning("ingestion_persist_failed canonical_url={} error={}", canonical_url, str(exc))
        await finalize_failed(db, ingestion_row.id, error_code="persist_failed", error_message=str(exc))
        yield _emit("FAILED", "PERSIST_FAILED")
        return

    yield _emit("INDEXING", "GENERATING_VECTOR_EMBEDDINGS")
    try:
        embedding_result = await upsert_resource_embedding(
            db,
            resource=resource_row,
            embeddings_provider=effective_embeddings,
        )
    except Exception as exc:
        logger.warning("ingestion_embedding_failed canonical_url={} error={}", canonical_url, str(exc))
        embedding_result = EmbeddingUpsertResult(ok=False, error_code="embedding_exception", error_message=str(exc))

    yield _emit("FINALIZING", "CLEANING_UP")
    final_res = await finalize_success(
        db,
        ingestion_row.id,
        resource_row=resource_row,
        confidence=confidence,
        classification=classification,
        embedding_result=embedding_result,
    )

    yield _emit("COMPLETED", "INGESTION_SUCCESSFUL", final_res.model_dump())
