from typing import Any, AsyncGenerator, cast
from uuid import uuid4

import pytest

import api.routers.ingest as ingest_router
from config import Settings


@pytest.mark.asyncio
@pytest.mark.parametrize("final_step", ["COMPLETED", "FAILED"])
async def test_ingest_endpoint_streams_sse_events(monkeypatch, final_step: str) -> None:
    """Verify ingest router returns a StreamingResponse with SSE events from the service."""
    import json

    async def fake_run_ingestion(db, *, request, settings, **kwargs) -> AsyncGenerator[str, None]:
        yield f"data: {json.dumps({'step': 'INITIALIZING', 'detail': 'CANONICALIZING_URL', 'data': None})}\n\n"
        yield f"data: {json.dumps({'step': final_step, 'detail': 'DONE', 'data': None})}\n\n"

    monkeypatch.setattr(ingest_router, "run_ingestion", fake_run_ingestion)

    response = await ingest_router.ingest(
        payload=ingest_router.IngestRequest(url="https://example.com"),
        db=object(),
        settings=Settings(jina_api_key="test-jina-key"),
        jina_provider=cast(Any, object()),
        og_fallback_provider=cast(Any, object()),
        classifier_provider=cast(Any, object()),
        embeddings_provider=cast(Any, object()),
    )

    assert response.media_type == "text/event-stream"

    events = []
    async for chunk in response.body_iterator:
        events.append(json.loads(chunk.removeprefix("data: ").strip()))

    assert events[0]["step"] == "INITIALIZING"
    assert events[-1]["step"] == final_step
