from __future__ import annotations

from typing import Any, cast
from unittest.mock import AsyncMock, MagicMock
from uuid import UUID

import pytest

import api.routers.resources as resources_router_module
import providers.classifier_agent as classifier_module
import services.chat_service as chat_service_module
import services.ingestion.dedup as ingestion_dedup_module
import services.ingestion.persist as ingestion_persist_module
import services.ingestion_service as ingestion_service_module
from config import Settings
from domain.confidence import compute_confidence
from exceptions import NotFoundError, ProviderError
from models.chat import ChatRequest, HybridSearchFilters, HybridSearchItem, QueryIntent, QueryPlan
from models.classification import ClassificationProviderResult, ClassificationResult
from models.resource import Resource
from models.resource_paper import ResourcePaper
from providers.chat_agent import ChatAgentProvider
from providers.classifier_agent import ClassifierAgentProvider
from providers.embeddings import EmbeddingsProvider
from utils.normalizer import canonicalize_url, normalize_identifier
from utils.text_builder import build_embedded_text
from utils.text_hash import sha256_text


def test_canonicalize_url_removes_tracking_params() -> None:
    """Verify URL canonicalization removes common tracking params."""
    canonical_url, domain = canonicalize_url("https://www.example.com/path/?utm_source=x&fbclid=123&foo=bar")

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


def test_normalize_identifier_trims_and_lowercases() -> None:
    """Identifier normalization should trim whitespace and lowercase."""
    assert normalize_identifier(" 10.1000/ABC ") == "10.1000/abc"
    assert normalize_identifier(" ") is None
    assert normalize_identifier(None) is None


def test_build_type_specific_payload_for_paper_normalizes_identifiers() -> None:
    """Paper payload mirrored into type_specific should normalize DOI/arXiv ids."""
    result = ClassificationResult(
        name="Paper",
        normalized_name="paper",
        resource_type="paper",
        main_categories=["research"],
        short_description="desc",
        doi=" 10.1000/ABC ",
        arxiv_id=" 2501.12345V2 ",
        venue="NeurIPS",
    )

    payload = ingestion_persist_module._build_type_specific_payload(result)

    assert payload is not None
    assert payload["doi"] == "10.1000/abc"
    assert payload["arxiv_id"] == "2501.12345v2"
    assert payload["venue"] == "NeurIPS"


@pytest.mark.asyncio
async def test_upsert_type_specific_metadata_routes_paper_to_paper_crud(monkeypatch) -> None:
    """Paper resources should persist via resource_paper CRUD."""
    paper_upsert = AsyncMock()
    article_upsert = AsyncMock()
    monkeypatch.setattr(
        ingestion_persist_module.resource_paper_crud,
        "upsert_by_resource_id",
        paper_upsert,
    )
    monkeypatch.setattr(
        ingestion_persist_module.resource_article_crud,
        "upsert_by_resource_id",
        article_upsert,
    )

    result = ClassificationResult(
        name="Paper",
        normalized_name="paper",
        resource_type="paper",
        main_categories=["research"],
        short_description="desc",
        doi="10.1000/abc",
    )

    await ingestion_persist_module._upsert_type_specific_metadata(
        object(),
        resource_id=UUID("00000000-0000-0000-0000-000000000010"),
        result=result,
    )

    paper_upsert.assert_awaited_once()
    article_upsert.assert_not_awaited()


@pytest.mark.asyncio
async def test_upsert_type_specific_metadata_routes_article_to_article_crud(monkeypatch) -> None:
    """Article resources should persist via resource_article CRUD."""
    paper_upsert = AsyncMock()
    article_upsert = AsyncMock()
    monkeypatch.setattr(
        ingestion_persist_module.resource_paper_crud,
        "upsert_by_resource_id",
        paper_upsert,
    )
    monkeypatch.setattr(
        ingestion_persist_module.resource_article_crud,
        "upsert_by_resource_id",
        article_upsert,
    )

    result = ClassificationResult(
        name="Article",
        normalized_name="article",
        resource_type="article",
        main_categories=["research"],
        short_description="desc",
        author_name="Jane Doe",
    )

    await ingestion_persist_module._upsert_type_specific_metadata(
        object(),
        resource_id=UUID("00000000-0000-0000-0000-000000000011"),
        result=result,
    )

    article_upsert.assert_awaited_once()
    paper_upsert.assert_not_awaited()


@pytest.mark.asyncio
async def test_ingestion_fails_when_classifier_returns_error_page(monkeypatch) -> None:
    """When the LLM signals is_error_page=True, ingestion should emit FAILED/ERROR_PAGE."""
    from models.ingestion import IngestRequest

    ingestion_id = UUID("00000000-0000-0000-0000-000000000099")
    monkeypatch.setattr(
        ingestion_service_module.ingestion_crud, "create", AsyncMock(return_value=MagicMock(id=ingestion_id))
    )
    monkeypatch.setattr(ingestion_service_module, "check_canonical_dedup", AsyncMock(return_value=None))
    jina_mock = MagicMock()
    jina_mock.fetch_markdown = AsyncMock(return_value="Page not found")
    monkeypatch.setattr(ingestion_service_module.resource_crud, "get_normalized_names", AsyncMock(return_value=[]))

    error_page_result = ClassificationResult(
        name="404",
        normalized_name="404",
        resource_type="tool",
        main_categories=["automation"],
        subcategories=[],
        short_description="Not found",
        is_error_page=True,
    )
    from models.classification import ClassificationProviderResult

    monkeypatch.setattr(
        ingestion_service_module,
        "classify_resource",
        AsyncMock(return_value=ClassificationProviderResult(result=error_page_result, model_name="test")),
    )
    finalize_mock = AsyncMock()
    monkeypatch.setattr(ingestion_service_module, "finalize_failed", finalize_mock)

    events = [
        event
        async for event in ingestion_service_module.run_ingestion(
            object(),
            request=IngestRequest(url="https://github.com/notexist/repo"),
            settings=Settings(jina_api_key="test-jina-key"),
            jina_provider=jina_mock,
            og_fallback_provider=MagicMock(),
        )
    ]

    assert any("ERROR_PAGE" in e for e in events)
    finalize_mock.assert_awaited_once()
    _, kwargs = finalize_mock.call_args
    assert kwargs["error_code"] == "error_page"


@pytest.mark.asyncio
async def test_check_paper_identifier_dedup_returns_existing_by_doi(monkeypatch) -> None:
    """Paper dedup should short-circuit ingestion when DOI matches an existing resource."""
    resource_id = UUID("00000000-0000-0000-0000-000000000020")
    ingestion_id = UUID("00000000-0000-0000-0000-000000000021")

    monkeypatch.setattr(
        ingestion_dedup_module.resource_paper_crud,
        "get_by_doi",
        AsyncMock(return_value=ResourcePaper(resource_id=resource_id, doi="10.1000/abc")),
    )
    monkeypatch.setattr(
        ingestion_dedup_module.resource_paper_crud,
        "get_by_arxiv_id",
        AsyncMock(return_value=None),
    )
    monkeypatch.setattr(
        ingestion_dedup_module.resource_crud,
        "get",
        AsyncMock(
            return_value=Resource(
                id=resource_id,
                name="Existing Paper",
                normalized_name="existing-paper",
                canonical_url="https://arxiv.org/abs/0000.00000",
                domain="arxiv.org",
                resource_type="paper",
                main_categories=["research"],
                short_description="desc",
                confidence_score=0.9,
            )
        ),
    )
    finalize_mock = AsyncMock(
        return_value=ingestion_dedup_module.IngestResponse(
            ingestion_id=str(ingestion_id),
            resource_id=str(resource_id),
            status="success",
            confidence_score=0.77,
        )
    )
    monkeypatch.setattr(ingestion_dedup_module, "_finalize_existing_duplicate", finalize_mock)

    result = ClassificationResult(
        name="Same Paper",
        normalized_name="same-paper",
        resource_type="paper",
        main_categories=["research"],
        short_description="desc",
        doi=" 10.1000/ABC ",
    )
    provider_meta = ClassificationProviderResult(
        result=result,
        model_name="openai/gpt-4.1-mini",
        prompt_version="v2",
    )

    response = await ingestion_dedup_module.check_paper_identifier_dedup(
        object(),
        canonical_url="https://example.com/paper",
        ingestion_id=ingestion_id,
        result=result,
        confidence_score=0.77,
        classification=provider_meta,
    )

    assert response is not None
    assert response.resource_id == str(resource_id)
    finalize_mock.assert_awaited_once()


@pytest.mark.asyncio
async def test_check_paper_identifier_dedup_skips_non_paper(monkeypatch) -> None:
    """Non-paper resources should not execute paper identifier dedup lookups."""
    get_by_doi = AsyncMock()
    monkeypatch.setattr(ingestion_dedup_module.resource_paper_crud, "get_by_doi", get_by_doi)

    result = ClassificationResult(
        name="Blog",
        normalized_name="blog",
        resource_type="article",
        main_categories=["research"],
        short_description="desc",
        doi="10.1000/abc",
    )
    provider_meta = ClassificationProviderResult(result=result, model_name="m", prompt_version="v2")

    response = await ingestion_dedup_module.check_paper_identifier_dedup(
        object(),
        canonical_url="https://medium.com/x",
        ingestion_id=UUID("00000000-0000-0000-0000-000000000022"),
        result=result,
        confidence_score=0.5,
        classification=provider_meta,
    )

    assert response is None
    get_by_doi.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_resource_enriches_type_specific_for_paper(monkeypatch) -> None:
    """Resources router should delegate detail resolution to resource CRUD."""
    resource_id = UUID("00000000-0000-0000-0000-000000000030")
    expected = Resource(
        id=resource_id,
        name="Paper",
        normalized_name="paper",
        canonical_url="https://arxiv.org/abs/1234.5678",
        domain="arxiv.org",
        resource_type="paper",
        main_categories=["research"],
        short_description="desc",
        type_specific={"venue": "NeurIPS", "doi": "10.1000/abc"},
    )
    get_detail_mock = AsyncMock(return_value=expected)
    monkeypatch.setattr(resources_router_module.resource_crud, "get_detail", get_detail_mock)

    resource = await resources_router_module.resources_detail(
        resource_id=resource_id,
        db=object(),
    )

    assert resource == expected
    get_detail_mock.assert_awaited_once()


@pytest.mark.asyncio
async def test_delete_resource_deletes_existing_resource(monkeypatch) -> None:
    """Resources router should delegate delete to resource CRUD."""
    resource_id = UUID("00000000-0000-0000-0000-000000000031")
    db = object()
    delete_mock = AsyncMock()
    monkeypatch.setattr(resources_router_module.resource_crud, "delete", delete_mock)

    response = await resources_router_module.resources_delete(resource_id=resource_id, db=db)

    delete_mock.assert_awaited_once_with(db, resource_id)
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_delete_resource_raises_when_missing(monkeypatch) -> None:
    """Resources router should bubble up CRUD not-found errors."""
    delete_mock = AsyncMock(side_effect=NotFoundError("Resource not found", code="resource_not_found"))
    monkeypatch.setattr(resources_router_module.resource_crud, "delete", delete_mock)

    with pytest.raises(NotFoundError, match="Resource not found"):
        await resources_router_module.resources_delete(
            resource_id=UUID("00000000-0000-0000-0000-000000000032"),
            db=object(),
        )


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


def test_chat_merge_filters_keeps_ui_resource_type_over_planner() -> None:
    """UI-selected resource_type should not be overwritten by planner output."""
    merged = chat_service_module._merge_filters(
        HybridSearchFilters(main_categories=["research"], resource_type=["model"]),
        ["paper"],
    )

    assert merged.main_categories == ["research"]
    assert merged.resource_type == ["model"]


@pytest.mark.asyncio
async def test_run_chat_falls_back_to_direct_search_when_planner_fails(monkeypatch) -> None:
    """Planner failure should preserve chat availability via direct hybrid search."""
    search_item = HybridSearchItem(
        resource_id=UUID("00000000-0000-0000-0000-000000000101"),
        name="Fallback Tool",
        canonical_url="https://example.com/fallback",
        short_description="desc",
        main_categories=["automation"],
        tags=[],
        review_status="auto_published",
        resource_type="tool",
        confidence_score=0.8,
        vector_score=0.7,
        text_score=0.3,
        hybrid_score=0.58,
    )
    search_mock = AsyncMock(return_value=chat_service_module.HybridSearchResult(items=[search_item]))
    answer_mock = AsyncMock(return_value="fallback answer")
    planner = MagicMock()
    planner.plan = AsyncMock(side_effect=ProviderError("planner down", code="planner_failed"))

    monkeypatch.setattr(chat_service_module, "search_hybrid", search_mock)

    response = await chat_service_module.run_chat(
        object(),
        request=ChatRequest(query="all papers", filters=HybridSearchFilters(main_categories=["research"])),
        settings=Settings(jina_api_key="test-jina-key"),
        embeddings_provider=cast(Any, object()),
        chat_provider=cast(Any, MagicMock(generate_answer=answer_mock)),
        query_planner=cast(Any, planner),
    )

    assert response.answer == "fallback answer"
    assert response.fallback_used is True
    search_mock.assert_awaited_once()
    expected_threshold = Settings(jina_api_key="test-jina-key").chat_similarity_threshold
    assert search_mock.await_args.kwargs["similarity_threshold"] == expected_threshold
    assert search_mock.await_args.kwargs["filters"] == HybridSearchFilters(main_categories=["research"])


@pytest.mark.asyncio
async def test_run_chat_listing_uses_list_by_type_and_skips_hybrid_search(monkeypatch) -> None:
    """Valid LISTING plans should hit list_by_type and avoid vector search."""
    listing_item = HybridSearchItem(
        resource_id=UUID("00000000-0000-0000-0000-000000000102"),
        name="Paper A",
        canonical_url="https://arxiv.org/abs/1234.5678",
        short_description="paper",
        main_categories=["research"],
        tags=[],
        review_status="auto_published",
        resource_type="paper",
        confidence_score=0.95,
    )
    planner = MagicMock()
    planner.plan = AsyncMock(
        return_value=QueryPlan(
            intent=QueryIntent.LISTING,
            semantic_query=None,
            resource_types=["paper"],
            filters=HybridSearchFilters(),
            similarity_threshold=0.0,
        )
    )
    list_mock = AsyncMock(return_value=[listing_item])
    search_mock = AsyncMock()
    answer_mock = AsyncMock(return_value="listing answer")

    monkeypatch.setattr(chat_service_module.crud_resource, "list_by_type", list_mock)
    monkeypatch.setattr(chat_service_module, "search_hybrid", search_mock)

    response = await chat_service_module.run_chat(
        object(),
        request=ChatRequest(query="all papers"),
        settings=Settings(jina_api_key="test-jina-key"),
        embeddings_provider=cast(Any, object()),
        chat_provider=cast(Any, MagicMock(generate_answer=answer_mock)),
        query_planner=cast(Any, planner),
    )

    assert response.answer == "listing answer"
    list_mock.assert_awaited_once()
    search_mock.assert_not_awaited()


@pytest.mark.asyncio
async def test_run_chat_listing_without_types_degrades_to_search_with_safe_threshold(monkeypatch) -> None:
    """LISTING plan without resource_types should degrade to SEARCH using default threshold."""
    planner = MagicMock()
    planner.plan = AsyncMock(
        return_value=QueryPlan(
            intent=QueryIntent.LISTING,
            semantic_query=None,
            resource_types=None,
            filters=HybridSearchFilters(),
            similarity_threshold=0.0,
        )
    )
    search_mock = AsyncMock(return_value=chat_service_module.HybridSearchResult(items=[]))
    answer_mock = AsyncMock(return_value="no matches")
    list_mock = AsyncMock()
    settings = Settings(jina_api_key="test-jina-key")

    monkeypatch.setattr(chat_service_module, "search_hybrid", search_mock)
    monkeypatch.setattr(chat_service_module.crud_resource, "list_by_type", list_mock)

    await chat_service_module.run_chat(
        object(),
        request=ChatRequest(query="all papers"),
        settings=settings,
        embeddings_provider=cast(Any, object()),
        chat_provider=cast(Any, MagicMock(generate_answer=answer_mock)),
        query_planner=cast(Any, planner),
    )

    list_mock.assert_not_awaited()
    search_mock.assert_awaited_once()
    assert search_mock.await_args.kwargs["similarity_threshold"] == settings.chat_similarity_threshold
