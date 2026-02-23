from __future__ import annotations

from uuid import UUID

import pytest

from backend.config import Settings
from backend.exceptions import ProviderError
from backend.models.resource import Resource
from backend.providers.embeddings import EmbeddingsProvider
from backend.utils.normalizer import canonicalize_url
from backend.utils.text_builder import build_embedded_text
from backend.utils.text_hash import sha256_text


def test_canonicalize_url_removes_tracking_params() -> None:
    """Verify URL canonicalization removes common tracking params."""
    canonical_url, domain = canonicalize_url(
        "https://www.example.com/path/?utm_source=x&fbclid=123&foo=bar"
    )

    assert domain == "example.com"
    assert canonical_url == "https://example.com/path?foo=bar"


def test_sha256_text_is_deterministic() -> None:
    """Verify hashing returns the same value for the same input."""
    first_hash = sha256_text("hello")
    second_hash = sha256_text("hello")

    assert first_hash == second_hash
    assert len(first_hash) == 64


def test_build_embedded_text_includes_core_fields() -> None:
    """Verify embedded text builder includes core resource fields."""
    resource = Resource(
        id=UUID("00000000-0000-0000-0000-000000000001"),
        name="Test Tool",
        normalized_name="test-tool",
        canonical_url="https://example.com",
        domain="example.com",
        resource_type="tool",
        main_categories=["automation"],
        short_description="Automates workflows.",
        use_cases=["Automate repetitive workflows"],
    )

    embedded_text = build_embedded_text(resource)

    assert "Test Tool" in embedded_text
    assert "automation" in embedded_text
    assert "Automates workflows." in embedded_text


@pytest.mark.asyncio
async def test_embeddings_provider_requires_openai_api_key() -> None:
    """Verify embeddings provider fails when OpenAI API key is missing."""
    provider = EmbeddingsProvider(
        Settings(
            openai_api_key="",
            embedding_model="openai:text-embedding-3-small",
        )
    )

    with pytest.raises(ProviderError):
        await provider.embed_text("hello")


@pytest.mark.asyncio
async def test_embeddings_provider_calls_openai_path(monkeypatch) -> None:
    """Verify embeddings provider delegates to OpenAI path when configured."""
    provider = EmbeddingsProvider(
        Settings(
            openai_api_key="test-key",
            embedding_model="openai:text-embedding-3-small",
        )
    )

    async def fake_embed_with_openai(text: str, model: str) -> list[float]:
        _ = text
        assert model == "text-embedding-3-small"
        return [0.1, 0.2, 0.3]

    monkeypatch.setattr(provider, "_embed_with_openai", fake_embed_with_openai)

    vector = await provider.embed_text("hello")

    assert vector == [0.1, 0.2, 0.3]


@pytest.mark.asyncio
async def test_embeddings_provider_invalid_model_format_raises() -> None:
    """Verify invalid embedding model format raises a provider error."""
    with pytest.raises(Exception):
        EmbeddingsProvider(
            Settings(
                openai_api_key="test-key",
                embedding_model="invalid-model-name",
            )
        )
