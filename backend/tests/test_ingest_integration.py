from uuid import uuid4

import pytest

import backend.api.routers.ingest as ingest_router
from backend.config import Settings
from backend.models.ingestion import IngestResponse


@pytest.mark.asyncio
@pytest.mark.parametrize("status", ["success", "partial_failed", "failed"])
async def test_ingest_endpoint_returns_pipeline_status(monkeypatch, status: str) -> None:
    """Verify ingest router returns the status produced by ingestion service."""

    async def fake_run_ingestion(db, *, request, settings):
        _ = db, request, settings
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
        lambda: Settings(openai_api_key="", jina_api_key="", allow_stub_embeddings_fallback=True),
    )

    response = await ingest_router.ingest(
        payload=ingest_router.IngestRequest(url="https://example.com"),
        db=object(),
    )

    assert response.ingestion_id == "ing-123"
    assert response.status == status
