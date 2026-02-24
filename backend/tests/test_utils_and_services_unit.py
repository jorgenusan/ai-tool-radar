from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import UUID

import pytest

import providers.classifier_agent as classifier_module
from config import Settings
from domain.confidence import compute_confidence
from exceptions import ProviderError
from models.chat import HybridSearchItem
from models.classification import ClassificationResult
from models.resource import Resource
from providers.chat_agent import ChatAgentProvider
from providers.classifier_agent import ClassifierAgentProvider
from providers.embeddings import EmbeddingsProvider
from utils.normalizer import canonicalize_url
from utils.text_builder import build_embedded_text
from utils.text_hash import sha256_text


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


def test_build_embedded_text_includes_paper_specific_fields() -> None:
    """Verify embedded text builder includes paper metadata when present."""
    resource = Resource(
        id=UUID("00000000-0000-0000-0000-000000000002"),
        name="Attention Is All You Need",
        normalized_name="attention-is-all-you-need",
        canonical_url="https://arxiv.org/abs/1706.03762",
        domain="arxiv.org",
        resource_type="paper",
        main_categories=["research"],
        short_description="Transformer architecture paper.",
        use_cases=["Reference for transformer-based systems"],
        type_specific={
            "abstract": "We propose a new simple network architecture, the Transformer.",
            "venue": "NeurIPS",
            "doi": "10.5555/example",
            "arxiv_id": "1706.03762",
        },
    )

    embedded_text = build_embedded_text(resource)

    assert "Transformer architecture paper." in embedded_text
    assert "NeurIPS" in embedded_text
    assert "1706.03762" in embedded_text


def test_build_embedded_text_includes_article_specific_fields() -> None:
    """Verify embedded text builder includes article metadata when present."""
    resource = Resource(
        id=UUID("00000000-0000-0000-0000-000000000003"),
        name="RAG in Production",
        normalized_name="rag-in-production",
        canonical_url="https://medium.com/example/rag-in-production",
        domain="medium.com",
        resource_type="article",
        main_categories=["embeddings-vector-search"],
        short_description="Practical guide to RAG systems.",
        use_cases=["Learn RAG implementation tradeoffs"],
        type_specific={
            "author_name": "Jane Doe",
            "source_name": "Medium",
            "article_kind": "tutorial",
            "reading_time_minutes": 12,
        },
    )

    embedded_text = build_embedded_text(resource)

    assert "RAG in Production" in embedded_text
    assert "Jane Doe" in embedded_text
    assert "tutorial" in embedded_text


@pytest.mark.asyncio
async def test_classifier_provider_parses_valid_llm_output(monkeypatch) -> None:
    """Verify classifier provider returns structured result via instructor."""
    provider = ClassifierAgentProvider(Settings(jina_api_key="test-jina-key"))

    expected_result = ClassificationResult(
        name="Test Tool",
        normalized_name="test-tool",
        resource_type="tool",
        main_categories=["automation"],
        subcategories=[],
        short_description="Desc",
        long_description="Long desc",
        use_cases=["Automate workflows"],
        technical_level="dev",
        business_model="freemium",
        stack_detected=["api"],
        tags=["automation"],
        github_url=None,
        verbalized_score=0.88,
        is_duplicate=False,
        duplicate_of_name=None,
    )

    mock_client = MagicMock()
    mock_client.chat.completions.create = AsyncMock(return_value=expected_result)
    monkeypatch.setattr(classifier_module, "_instructor_client", mock_client)

    result = await provider.classify(
        url="https://example.com",
        content="content",
        existing_names=[],
    )

    assert result.result.normalized_name == "test-tool"
    assert result.model_name == "openai/gpt-4.1-mini"


@pytest.mark.asyncio
async def test_classifier_provider_raises_on_llm_failure(monkeypatch) -> None:
    """Verify classifier provider raises ProviderError when LLM fails."""
    provider = ClassifierAgentProvider(Settings(jina_api_key="test-jina-key"))

    mock_client = MagicMock()
    mock_client.chat.completions.create = AsyncMock(side_effect=Exception("LLM error"))
    monkeypatch.setattr(classifier_module, "_instructor_client", mock_client)

    with pytest.raises(ProviderError):
        await provider.classify(url="https://example.com", content="content", existing_names=[])


@pytest.mark.asyncio
async def test_chat_provider_returns_llm_content(monkeypatch) -> None:
    """Verify chat provider returns grounded LLM content."""
    import litellm

    provider = ChatAgentProvider(Settings(jina_api_key="test-jina-key"))

    fake_response = MagicMock()
    fake_response.choices[0].message.content = "Use Test Tool because it matches automation workflows."
    monkeypatch.setattr(litellm, "acompletion", AsyncMock(return_value=fake_response))

    answer = await provider.generate_answer(
        query="automation tool",
        results=[
            HybridSearchItem(
                resource_id=UUID("00000000-0000-0000-0000-000000000010"),
                name="Test Tool",
                canonical_url="https://example.com",
                short_description="Automation tool",
                main_categories=["automation"],
                tags=["workflow"],
                review_status="auto_published",
                confidence_score=0.9,
                vector_score=0.9,
                text_score=0.8,
                hybrid_score=0.88,
            )
        ],
    )

    assert "Test Tool" in answer


@pytest.mark.asyncio
async def test_embeddings_provider_calls_litellm(monkeypatch) -> None:
    """Verify embeddings provider delegates to litellm.aembedding."""
    import litellm

    provider = EmbeddingsProvider(Settings(jina_api_key="test-jina-key"))

    fake_response = MagicMock()
    fake_response.data = [{"embedding": [0.1, 0.2, 0.3]}]
    monkeypatch.setattr(litellm, "aembedding", AsyncMock(return_value=fake_response))

    vector = await provider.embed_text("hello")

    assert vector == [0.1, 0.2, 0.3]


@pytest.mark.asyncio
async def test_embeddings_provider_raises_on_litellm_error(monkeypatch) -> None:
    """Verify embeddings provider wraps litellm errors as ProviderError."""
    import litellm

    provider = EmbeddingsProvider(Settings(jina_api_key="test-jina-key"))

    monkeypatch.setattr(litellm, "aembedding", AsyncMock(side_effect=Exception("API error")))

    with pytest.raises(ProviderError):
        await provider.embed_text("hello")


# ---------------------------------------------------------------------------
# domain/confidence
# ---------------------------------------------------------------------------


def _make_result(**overrides) -> ClassificationResult:
    defaults = dict(
        name="Test Tool",
        normalized_name="test-tool",
        resource_type="tool",
        main_categories=["automation"],
        subcategories=[],
        short_description="Automates repetitive workflows efficiently.",
        long_description="A detailed description.",
        use_cases=["Automate workflows"],
        technical_level="dev",
        business_model="freemium",
        stack_detected=[],
        tags=[],
        github_url="https://github.com/example/tool",
        verbalized_score=None,
        is_duplicate=False,
        duplicate_of_name=None,
    )
    defaults.update(overrides)
    return ClassificationResult(**defaults)


def test_confidence_deterministic_only_when_no_verbalized() -> None:
    """When verbalized_score is None, method is deterministic_only."""
    result = _make_result(verbalized_score=None)
    cr = compute_confidence(result=result, content="x" * 6000, used_jina=True)

    assert cr.method == "deterministic_only"
    assert cr.signals.verbalized_score is None
    assert 0.0 <= cr.final_score <= 1.0


def test_confidence_ensemble_when_verbalized_present() -> None:
    """When verbalized_score is provided, method is ensemble."""
    result = _make_result(verbalized_score=0.9)
    cr = compute_confidence(result=result, content="x" * 6000, used_jina=True)

    assert cr.method == "ensemble"
    assert cr.signals.verbalized_score == 0.9


def test_confidence_jina_scores_higher_than_og_fallback() -> None:
    """Jina source should produce a higher score than OG fallback, all else equal."""
    result = _make_result()
    content = "x" * 3000

    jina_cr = compute_confidence(result=result, content=content, used_jina=True)
    og_cr = compute_confidence(result=result, content=content, used_jina=False)

    assert jina_cr.final_score > og_cr.final_score


def test_confidence_invalid_taxonomy_lowers_score() -> None:
    """Invalid main categories should reduce the deterministic score."""
    valid = _make_result(main_categories=["automation"])
    invalid = _make_result(main_categories=["not-a-real-category"])
    content = "x" * 3000

    valid_cr = compute_confidence(result=valid, content=content, used_jina=True)
    invalid_cr = compute_confidence(result=invalid, content=content, used_jina=True)

    assert valid_cr.final_score > invalid_cr.final_score


def test_confidence_final_score_clamped() -> None:
    """Final score must always be within [0.0, 1.0]."""
    result = _make_result(verbalized_score=1.0)
    cr = compute_confidence(result=result, content="x" * 100000, used_jina=True)

    assert 0.0 <= cr.final_score <= 1.0
