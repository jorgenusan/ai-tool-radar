import pytest

import backend.api.routers.chat as chat_router
from backend.config import Settings
from backend.models.chat import ChatResponse


@pytest.mark.asyncio
async def test_health_endpoint(client) -> None:
    """Verify the health endpoint responds successfully."""
    response = await client.get("/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_chat_endpoint_returns_service_response(monkeypatch) -> None:
    """Verify chat router delegates to chat service and returns its payload."""

    async def fake_run_chat(db, *, request, embeddings_provider, chat_provider):
        _ = db, request, embeddings_provider, chat_provider
        return ChatResponse(
            answer="Found 1 matching resources.",
            results=[],
            fallback_used=False,
        )

    monkeypatch.setattr(chat_router, "run_chat", fake_run_chat)
    monkeypatch.setattr(
        chat_router,
        "get_settings",
        lambda: Settings(openai_api_key="test-key", jina_api_key="test-jina-key"),
    )

    response = await chat_router.chat(
        payload=chat_router.ChatRequest(query="tool for automation"),
        db=object(),
    )

    assert response.answer == "Found 1 matching resources."
    assert response.fallback_used is False
    assert response.results == []
