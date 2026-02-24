from __future__ import annotations

from uuid import UUID

from supabase import AsyncClient

from models.resource_paper import ResourcePaper, ResourcePaperUpsert


class CRUDResourcePaper:
    """CRUD operations for paper-specific resource metadata."""

    table_name = "resource_papers"

    async def get_by_resource_id(self, db: AsyncClient, resource_id: UUID) -> ResourcePaper | None:
        """Fetch paper metadata for a resource."""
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
        return ResourcePaper(**row)

    async def upsert_by_resource_id(
        self,
        db: AsyncClient,
        payload: ResourcePaperUpsert,
    ) -> ResourcePaper:
        """Upsert paper metadata using resource_id as the conflict target."""
        data = payload.model_dump(mode="json", exclude_none=True)
        response = (
            await db.table(self.table_name)
            .upsert(data, on_conflict="resource_id", default_to_null=False)
            .execute()
        )
        return ResourcePaper(**response.data[0])

    async def get_by_doi(self, db: AsyncClient, doi: str) -> ResourcePaper | None:
        """Fetch paper metadata by DOI."""
        response = (
            await db.table(self.table_name)
            .select("*")
            .eq("doi", doi)
            .limit(1)
            .execute()
        )
        row = response.data[0] if response.data else None
        if not row:
            return None
        return ResourcePaper(**row)

    async def get_by_arxiv_id(self, db: AsyncClient, arxiv_id: str) -> ResourcePaper | None:
        """Fetch paper metadata by arXiv identifier."""
        response = (
            await db.table(self.table_name)
            .select("*")
            .eq("arxiv_id", arxiv_id)
            .limit(1)
            .execute()
        )
        row = response.data[0] if response.data else None
        if not row:
            return None
        return ResourcePaper(**row)


resource_paper = CRUDResourcePaper()
