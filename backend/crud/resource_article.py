from __future__ import annotations

from uuid import UUID

from supabase import AsyncClient

from models.resource_article import ResourceArticle, ResourceArticleUpsert


class CRUDResourceArticle:
    table_name = "resource_articles"

    async def get_by_resource_id(self, db: AsyncClient, resource_id: UUID) -> ResourceArticle | None:
        """Fetch article metadata for a resource."""
        response = (
            await db.table(self.table_name)
            .select("*")
            .eq("resource_id", str(resource_id))
            .limit(1)
            .execute()
        )
        row = response.data[0] if response.data else None
        if not row:
            return None
        return ResourceArticle(**row)

    async def upsert_by_resource_id(
        self,
        db: AsyncClient,
        payload: ResourceArticleUpsert,
    ) -> ResourceArticle:
        """Upsert article metadata using resource_id as the conflict target."""
        data = payload.model_dump(mode="json", exclude_none=True)
        response = (
            await db.table(self.table_name)
            .upsert(data, on_conflict="resource_id", default_to_null=False)
            .execute()
        )
        return ResourceArticle(**response.data[0])


resource_article = CRUDResourceArticle()
