from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query

from crud.resource import resource as resource_crud
from db.client import get_db
from db.rpc import match_resources_hybrid
from dependencies import get_embeddings_provider
from providers.embeddings import EmbeddingsProvider
from services.embedding_service import upsert_resource_embedding

router = APIRouter(prefix="/debug", tags=["debug"])


@router.get("/search")
async def debug_search(
    q: str = Query(..., description="Search query"),
    threshold: float = Query(default=0.0, description="Similarity threshold (0 = no filter)"),
    limit: int = Query(default=20),
    db: Any = Depends(get_db),
    embeddings_provider: EmbeddingsProvider = Depends(get_embeddings_provider),
) -> dict:
    """Return raw hybrid search scores for a query. Dev only."""
    items = await match_resources_hybrid(
        db,
        query_embedding=await embeddings_provider.embed_text(q),
        match_count=limit,
        query_text=q,
        similarity_threshold=threshold,
    )
    return {
        "query": q,
        "threshold_applied": threshold,
        "total_returned": len(items),
        "results": [
            {
                "name": item.name,
                "vector_score": round(item.vector_score, 4),
                "text_score": round(item.text_score, 4),
                "hybrid_score": round(item.hybrid_score, 4),
                "confidence_score": item.confidence_score,
                "review_status": item.review_status,
            }
            for item in items
        ],
    }


@router.post("/reembed")
async def debug_reembed(
    db: Any = Depends(get_db),
    embeddings_provider: EmbeddingsProvider = Depends(get_embeddings_provider),
) -> dict:
    """Re-embed all resources using the current text_builder. Dev only."""
    resources, total = await resource_crud.get_multi(db, limit=500)
    results = []
    for resource in resources:
        result = await upsert_resource_embedding(
            db, resource=resource, embeddings_provider=embeddings_provider
        )
        results.append({"name": resource.name, "ok": result.ok, "error": result.error_code})
    return {"total": total, "processed": len(results), "results": results}
