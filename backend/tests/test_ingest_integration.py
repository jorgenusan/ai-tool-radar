from typing import Any, cast
from uuid import uuid4

import pytest

import api.routers.ingest as ingest_router
from config import Settings
from models.ingestion import IngestResponse


@pytest.mark.asyncio
@pytest.mark.parametrize("status", ["success", "partial_failed", "failed"])
async def test_ingest_endpoint_returns_pipeline_status(monkeypatch, status: str) -> None:
    """Verify ingest router returns the status produced by ingestion service."""

    async def fake_run_ingestion(db, *, request, settings, **kwargs):
        _ = db, request, settings, kwargs
        return IngestResponse(
            ingestion_id="ing-123",
            resource_id=str(uuid4()) if status != "failed" else None,
            status=status,
            confidence_score=0.8 if status != "failed" else None,
        )

    monkeypatch.setattr(ingest_router, "run_ingestion", fake_run_ingestion)
    monkeypatch.setattr(
        ingest_router,
        "get_settings",
        lambda: Settings(openai_api_key="test-key", jina_api_key="test-jina-key"),
    )

    response = await ingest_router.ingest(
        payload=ingest_router.IngestRequest(url="https://example.com"),
        db=object(),
        settings=Settings(openai_api_key="test-key", jina_api_key="test-jina-key"),
        jina_provider=cast(Any, object()),
        og_fallback_provider=cast(Any, object()),
        classifier_provider=cast(Any, object()),
        embeddings_provider=cast(Any, object()),
    )

    assert response.ingestion_id == "ing-123"
    assert response.status == status
