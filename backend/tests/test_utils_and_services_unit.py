from __future__ import annotations

from uuid import UUID

import pytest

from backend.config import Settings
from backend.models.resource import Resource
from backend.providers.embeddings import EMBEDDING_DIMENSION, EmbeddingsProvider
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
async def test_embeddings_provider_stub_fallback_is_deterministic() -> None:
    """Verify stub embeddings fallback returns deterministic vectors."""
    provider = EmbeddingsProvider(
        Settings(
            openai_api_key="",
            embedding_model="openai:text-embedding-3-small",
            allow_stub_embeddings_fallback=True,
        )
    )

    first_vector = await provider.embed_text("hello")
    second_vector = await provider.embed_text("hello")

    assert len(first_vector) == EMBEDDING_DIMENSION
    assert first_vector == second_vector


@pytest.mark.asyncio
async def test_embeddings_provider_invalid_model_format_raises() -> None:
    """Verify invalid embedding model format raises a provider error."""
    with pytest.raises(Exception):
        EmbeddingsProvider(
            Settings(
                embedding_model="invalid-model-name",
                allow_stub_embeddings_fallback=True,
            )
        )
