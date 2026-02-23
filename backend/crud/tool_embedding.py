from __future__ import annotations

from supabase import AsyncClient

from models.embedding import ToolEmbedding, ToolEmbeddingUpsert


class CRUDToolEmbedding:
    """CRUD operations for tool embeddings."""

    table_name = "tool_embeddings"

    async def upsert(self, db: AsyncClient, payload: ToolEmbeddingUpsert) -> ToolEmbedding:
        """Upsert a tool embedding row by resource_id."""
        data = payload.model_dump(mode="json", exclude_none=True)
        response = (
            await db.table(self.table_name)
            .upsert(data, on_conflict="resource_id", default_to_null=False)
            .execute()
        )
        return ToolEmbedding(**response.data[0])


tool_embedding = CRUDToolEmbedding()
