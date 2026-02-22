from typing import Any

from fastapi import APIRouter, Depends

from backend.config import get_settings
from backend.db.client import get_db
from backend.models.ingestion import IngestRequest, IngestResponse
from backend.services.ingestion_service import run_ingestion

router = APIRouter(prefix="/ingest")


@router.post("", response_model=IngestResponse)
async def ingest(
    payload: IngestRequest,
    db: Any = Depends(get_db),
) -> IngestResponse:
    """Run the synchronous ingestion pipeline for a URL."""
    settings = get_settings()
    return await run_ingestion(db, request=payload, settings=settings)
