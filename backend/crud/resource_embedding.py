from __future__ import annotations

from supabase import AsyncClient

from models.embedding import ResourceEmbedding, ResourceEmbeddingUpsert


class CRUDResourceEmbedding:
    """CRUD operations for resource embeddings."""

    table_name = "resource_embeddings"

    async def upsert(self, db: AsyncClient, payload: ResourceEmbeddingUpsert) -> ResourceEmbedding:
        """Upsert a resource embedding row by resource_id."""
        data = payload.model_dump(mode="json", exclude_none=True)
        response = (
            await db.table(self.table_name)
            .upsert(data, on_conflict="resource_id", default_to_null=False)
            .execute()
        )
        return ResourceEmbedding(**response.data[0])


resource_embedding = CRUDResourceEmbedding()
