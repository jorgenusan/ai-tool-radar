from typing import Any

from fastapi import APIRouter, Depends

from backend.config import Settings, get_settings
from backend.db.client import get_db
from backend.dependencies import (
    get_classifier_agent_provider,
    get_embeddings_provider,
    get_jina_provider,
    get_og_fallback_provider,
)
from backend.models.ingestion import IngestRequest, IngestResponse
from backend.providers.classifier_agent import ClassifierAgentProvider
from backend.providers.embeddings import EmbeddingsProvider
from backend.providers.jina import JinaProvider
from backend.providers.og_fallback import OGFallbackProvider
from backend.services.ingestion_service import run_ingestion

router = APIRouter(prefix="/ingest")


@router.post("", response_model=IngestResponse)
async def ingest(
    payload: IngestRequest,
    db: Any = Depends(get_db),
    settings: Settings = Depends(get_settings),
    jina_provider: JinaProvider = Depends(get_jina_provider),
    og_fallback_provider: OGFallbackProvider = Depends(get_og_fallback_provider),
    classifier_provider: ClassifierAgentProvider = Depends(get_classifier_agent_provider),
    embeddings_provider: EmbeddingsProvider = Depends(get_embeddings_provider),
) -> IngestResponse:
    """Run the synchronous ingestion pipeline for a URL."""
    return await run_ingestion(
        db,
        request=payload,
        settings=settings,
        jina_provider=jina_provider,
        og_fallback_provider=og_fallback_provider,
        classifier_provider=classifier_provider,
        embeddings_provider=embeddings_provider,
    )
