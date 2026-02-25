from __future__ import annotations

from uuid import UUID

from supabase import AsyncClient

from crud.resource_article import resource_article as resource_article_crud
from crud.resource_paper import resource_paper as resource_paper_crud
from exceptions import NotFoundError
from models.chat import HybridSearchItem
from models.resource import Resource, ResourceCreate, ResourceUpdate


class CRUDResource:
    """CRUD operations for resources."""

    table_name = "resources"

    async def get(self, db: AsyncClient, resource_id: UUID) -> Resource | None:
        """Fetch a resource by ID."""
        response = (
            await db.table(self.table_name)
            .select("*")
            .eq("id", str(resource_id))
            .limit(1)
            .execute()
        )
        row = response.data[0] if response.data else None
        if not row:
            return None
        return Resource(**row)

    async def get_detail(self, db: AsyncClient, resource_id: UUID) -> Resource:
        """Fetch a resource enriched with type-specific metadata when available."""
        resource = await self.get(db, resource_id)
        if resource is None:
            raise NotFoundError("Resource not found", code="resource_not_found")
        type_specific: dict[str, object] | None = None

        if resource.resource_type == "paper":
            paper = await resource_paper_crud.get_by_resource_id(db, resource_id)
            if paper is not None:
                type_specific = paper.model_dump(
                    mode="json",
                    exclude={"resource_id", "created_at", "updated_at"},
                    exclude_none=True,
                )
        elif resource.resource_type == "article":
            article = await resource_article_crud.get_by_resource_id(db, resource_id)
            if article is not None:
                type_specific = article.model_dump(
                    mode="json",
                    exclude={"resource_id", "created_at", "updated_at"},
                    exclude_none=True,
                )

        if type_specific is None:
            return resource
        return resource.model_copy(update={"type_specific": type_specific})

    async def get_multi(
        self,
        db: AsyncClient,
        *,
        main_category: str | None = None,
        business_model: str | None = None,
        technical_level: str | None = None,
        q: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[Resource], int]:
        """List resources with basic filters and pagination."""
        query = db.table(self.table_name).select("*", count="exact")
        if main_category:
            query = query.contains("main_categories", [main_category])
        if business_model:
            query = query.eq("business_model", business_model)
        if technical_level:
            query = query.eq("technical_level", technical_level)
        if q:
            query = query.text_search("fts", q)
        query = query.order("created_at", desc=True).range(offset, offset + limit - 1)
        response = await query.execute()
        rows = response.data or []
        return [Resource(**row) for row in rows], int(response.count or 0)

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
            .limit(1)
            .execute()
        )
        row = response.data[0] if response.data else None
        if not row:
            return None
        return Resource(**row)

    async def get_by_canonical_url(self, db: AsyncClient, canonical_url: str) -> Resource | None:
        """Fetch a resource by canonical URL."""
        response = (
            await db.table(self.table_name)
            .select("*")
            .eq("canonical_url", canonical_url)
            .limit(1)
            .execute()
        )
        row = response.data[0] if response.data else None
        if not row:
            return None
        return Resource(**row)

    async def get_normalized_names(self, db: AsyncClient) -> list[str]:
        """Return all normalized resource names."""
        response = await db.table(self.table_name).select("normalized_name").execute()
        return [row["normalized_name"] for row in (response.data or [])]

    async def upsert(self, db: AsyncClient, payload: ResourceCreate) -> Resource:
        """Upsert a resource using canonical URL as conflict target."""
        data = payload.model_dump(mode="json", exclude_none=True)
        response = (
            await db.table(self.table_name)
            .upsert(data, on_conflict="canonical_url", default_to_null=False)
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
        if not response.data:
            raise NotFoundError("Resource not found", code="resource_not_found")
        return Resource(**response.data[0])

    async def delete(self, db: AsyncClient, resource_id: UUID) -> None:
        """Delete a resource by ID."""
        response = await db.table(self.table_name).delete().eq("id", str(resource_id)).execute()
        if not response.data:
            raise NotFoundError("Resource not found", code="resource_not_found")

    async def list_by_type(
        self,
        db: AsyncClient,
        *,
        resource_types: list[str] | None,
        limit: int = 20,
    ) -> list[HybridSearchItem]:
        """List active resources by type, ordered by confidence score descending.

        Args:
            db: Supabase async client.
            resource_types: Resource types to filter by. If None, return all types.
            limit: Maximum number of results.

        Returns:
            List of HybridSearchItem with score fields set to None.
        """
        query = (
            db.table(self.table_name)
            .select(
                "id, name, canonical_url, short_description, "
                "main_categories, tags, review_status, resource_type, confidence_score"
            )
            .eq("status", "active")
        )
        if resource_types:
            query = query.in_("resource_type", resource_types)
        query = query.order("confidence_score", desc=True).limit(limit)
        response = await query.execute()
        return [
            HybridSearchItem(
                resource_id=row["id"],
                name=row["name"],
                canonical_url=row["canonical_url"],
                short_description=row["short_description"],
                main_categories=row.get("main_categories") or [],
                tags=row.get("tags") or [],
                review_status=row.get("review_status", ""),
                resource_type=row.get("resource_type", ""),
                confidence_score=row.get("confidence_score"),
                vector_score=None,
                text_score=None,
                hybrid_score=None,
            )
            for row in (response.data or [])
        ]


resource = CRUDResource()
