from __future__ import annotations

from uuid import UUID

from supabase import AsyncClient

from backend.models.resource import Resource, ResourceCreate, ResourceUpdate


class CRUDResource:
    """CRUD operations for resources."""

    table_name = "resources"

    async def get(self, db: AsyncClient, resource_id: UUID) -> Resource | None:
        """Fetch a resource by ID."""
        response = (
            await db.table(self.table_name)
            .select("*")
            .eq("id", str(resource_id))
            .maybe_single()
            .execute()
        )
        return Resource(**response.data) if response.data else None

    async def get_by_normalized_name(
        self,
        db: AsyncClient,
        normalized_name: str,
    ) -> Resource | None:
        """Fetch a resource by normalized name."""
        response = (
            await db.table(self.table_name)
            .select("*")
            .eq("normalized_name", normalized_name)
            .maybe_single()
            .execute()
        )
        return Resource(**response.data) if response.data else None

    async def get_normalized_names(self, db: AsyncClient) -> list[str]:
        """Return all normalized resource names."""
        response = await db.table(self.table_name).select("normalized_name").execute()
        return [row["normalized_name"] for row in (response.data or [])]

    async def upsert(self, db: AsyncClient, payload: ResourceCreate) -> Resource:
        """Upsert a resource using canonical URL as conflict target."""
        response = (
            await db.table(self.table_name)
            .upsert(payload.model_dump(), on_conflict="canonical_url")
            .execute()
        )
        return Resource(**response.data[0])

    async def update(self, db: AsyncClient, resource_id: UUID, payload: ResourceUpdate) -> Resource:
        """Update a resource by ID."""
        response = (
            await db.table(self.table_name)
            .update(payload.model_dump(exclude_unset=True))
            .eq("id", str(resource_id))
            .execute()
        )
        return Resource(**response.data[0])


resource = CRUDResource()
