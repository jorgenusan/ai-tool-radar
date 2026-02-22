from __future__ import annotations

from datetime import UTC, datetime

from loguru import logger
from supabase import AsyncClient

from backend.crud.tool_embedding import tool_embedding
from backend.models.embedding import EmbeddingUpsertResult, ToolEmbeddingUpsert
from backend.models.resource import Resource
from backend.providers.embeddings import EMBEDDING_DIMENSION, EmbeddingsProvider
from backend.utils.text_builder import build_embedded_text
from backend.utils.text_hash import sha256_text


async def upsert_resource_embedding(
    db: AsyncClient,
    *,
    resource: Resource,
    embeddings_provider: EmbeddingsProvider,
) -> EmbeddingUpsertResult:
    """Generate and persist the embedding for a resource."""
    try:
        embedded_text = build_embedded_text(resource)
        embedded_text_hash = sha256_text(embedded_text)
        vector = await embeddings_provider.embed_text(embedded_text)

        payload = ToolEmbeddingUpsert(
            resource_id=resource.id,
            embedding_model=embeddings_provider.model_name,
            embedding_dim=EMBEDDING_DIMENSION,
            embedded_text=embedded_text,
            embedded_text_hash=embedded_text_hash,
            embedding=vector,
            indexed_at=datetime.now(UTC),
        )
        await tool_embedding.upsert(db, payload)
        logger.info(
            "embedding_generated resource_id={} model={}",
            str(resource.id),
            embeddings_provider.model_name,
        )
        return EmbeddingUpsertResult(
            ok=True,
            embedding_model=embeddings_provider.model_name,
            embedded_text_hash=embedded_text_hash,
        )
    except Exception as exc:
        logger.warning(
            "embedding_failed resource_id={} code={} error={}",
            str(resource.id),
            "embedding_upsert_failed",
            str(exc),
        )
        return EmbeddingUpsertResult(
            ok=False,
            embedding_model=embeddings_provider.model_name,
            error_code="embedding_upsert_failed",
            error_message=str(exc),
        )
