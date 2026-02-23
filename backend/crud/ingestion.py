from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from supabase import AsyncClient

from models.ingestion import Ingestion, IngestionCreate, IngestionStatusUpdate


class CRUDIngestion:
    """CRUD operations for ingestions."""

    table_name = "ingestions"

    async def create(self, db: AsyncClient, payload: IngestionCreate) -> Ingestion:
        """Create an ingestion row."""
        data = payload.model_dump(mode="json", exclude_none=True)
        response = (
            await db.table(self.table_name).insert(data, default_to_null=False).execute()
        )
        return Ingestion(**response.data[0])

    async def update_status(
        self,
        db: AsyncClient,
        ingestion_id: UUID,
        payload: IngestionStatusUpdate,
    ) -> Ingestion:
        """Update ingestion status and metadata."""
        data = payload.model_dump(exclude_unset=True, mode="json")
        if payload.status in {"success", "partial_failed", "failed"} and "finished_at" not in data:
            data["finished_at"] = datetime.now(UTC).isoformat()
        response = (
            await db.table(self.table_name).update(data).eq("id", str(ingestion_id)).execute()
        )
        return Ingestion(**response.data[0])


ingestion = CRUDIngestion()
