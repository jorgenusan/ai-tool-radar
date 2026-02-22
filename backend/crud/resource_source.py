from __future__ import annotations

from supabase import AsyncClient

from backend.models.resource import ResourceSourceCreate


class CRUDResourceSource:
    """CRUD operations for resource sources."""

    table_name = "resource_sources"

    async def create(self, db: AsyncClient, payload: ResourceSourceCreate) -> dict:
        """Create a resource source row."""
        response = await db.table(self.table_name).insert(payload.model_dump(mode="json")).execute()
        return response.data[0]


resource_source = CRUDResourceSource()

