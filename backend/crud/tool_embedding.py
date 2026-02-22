from __future__ import annotations

from supabase import AsyncClient

from backend.models.embedding import ToolEmbedding, ToolEmbeddingUpsert


class CRUDToolEmbedding:
    """CRUD operations for tool embeddings."""

    table_name = "tool_embeddings"

    async def upsert(self, db: AsyncClient, payload: ToolEmbeddingUpsert) -> ToolEmbedding:
        """Upsert a tool embedding row by resource_id."""
        response = (
            await db.table(self.table_name)
            .upsert(payload.model_dump(mode="json"), on_conflict="resource_id")
            .execute()
        )
        return ToolEmbedding(**response.data[0])


tool_embedding = CRUDToolEmbedding()

