from typing import Any, cast

import pytest

import api.routers.chat as chat_router
from models.chat import ChatResponse


@pytest.mark.asyncio
async def test_health_endpoint(client) -> None:
    """Verify the health endpoint responds successfully."""
    response = await client.get("/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_chat_endpoint_returns_service_response(monkeypatch) -> None:
    """Verify chat router delegates to chat service and returns its payload."""

    async def fake_run_chat(db, *, request, settings, embeddings_provider, chat_provider, query_planner):
        _ = db, request, settings, embeddings_provider, chat_provider, query_planner
        return ChatResponse(
            answer="Found 1 matching resources.",
            results=[],
            fallback_used=False,
        )

    monkeypatch.setattr(chat_router, "run_chat", fake_run_chat)

    response = await chat_router.chat(
        payload=chat_router.ChatRequest(query="tool for automation"),
        db=object(),
        embeddings_provider=cast(Any, object()),
        chat_provider=cast(Any, object()),
        query_planner=cast(Any, object()),
    )

    assert response.answer == "Found 1 matching resources."
    assert response.fallback_used is False
    assert response.results == []
