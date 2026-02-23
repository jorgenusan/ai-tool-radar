from __future__ import annotations

from supabase import AsyncClient

from models.resource import ResourceSourceCreate


class CRUDResourceSource:
    """CRUD operations for resource sources."""

    table_name = "resource_sources"

    async def exists(self, db: AsyncClient, *, resource_id: str, source_url: str) -> bool:
        """Return whether a resource source already exists."""
        response = (
            await db.table(self.table_name)
            .select("id")
            .eq("resource_id", resource_id)
            .eq("source_url", source_url)
            .limit(1)
            .execute()
        )
        return bool(response.data)

    async def create(self, db: AsyncClient, payload: ResourceSourceCreate) -> dict:
        """Create a resource source row."""
        data = payload.model_dump(mode="json", exclude_none=True)
        response = (
            await db.table(self.table_name).insert(data, default_to_null=False).execute()
        )
        return response.data[0]

    async def create_if_missing(
        self,
        db: AsyncClient,
        payload: ResourceSourceCreate,
    ) -> dict | None:
        """Create a resource source only if it does not already exist."""
        if await self.exists(
            db,
            resource_id=str(payload.resource_id),
            source_url=payload.source_url,
        ):
            return None
        return await self.create(db, payload)


resource_source = CRUDResourceSource()
