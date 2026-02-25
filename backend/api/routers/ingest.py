from typing import Any

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from config import Settings, get_settings
from db.client import get_db
from dependencies import (
    get_classifier_agent_provider,
    get_embeddings_provider,
    get_jina_provider,
    get_og_fallback_provider,
)
from models.ingestion import IngestRequest
from providers.classifier_agent import ClassifierAgentProvider
from providers.embeddings import EmbeddingsProvider
from providers.jina import JinaProvider
from providers.og_fallback import OGFallbackProvider
from services.ingestion_service import run_ingestion

router = APIRouter(prefix="/ingest")


@router.post("")
async def ingest(
    payload: IngestRequest,
    db: Any = Depends(get_db),
    settings: Settings = Depends(get_settings),
    jina_provider: JinaProvider = Depends(get_jina_provider),
    og_fallback_provider: OGFallbackProvider = Depends(get_og_fallback_provider),
    classifier_provider: ClassifierAgentProvider = Depends(get_classifier_agent_provider),
    embeddings_provider: EmbeddingsProvider = Depends(get_embeddings_provider),
) -> StreamingResponse:
    """Run the ingestion pipeline for a URL, streaming progress as SSE."""
    return StreamingResponse(
        run_ingestion(
            db,
            request=payload,
            settings=settings,
            jina_provider=jina_provider,
            og_fallback_provider=og_fallback_provider,
            classifier_provider=classifier_provider,
            embeddings_provider=embeddings_provider,
        ),
        media_type="text/event-stream",
    )
