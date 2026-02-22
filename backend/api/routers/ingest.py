from fastapi import APIRouter, Depends
from supabase import AsyncClient

from backend.config import Settings, get_settings
from backend.db.client import get_db
from backend.models.ingestion import IngestRequest, IngestResponse
from backend.services.ingestion_service import run_ingestion

router = APIRouter(prefix="/ingest")


@router.post("", response_model=IngestResponse)
async def ingest(
    request: IngestRequest,
    db: AsyncClient = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> IngestResponse:
    """Run the synchronous ingestion pipeline for a URL."""
    return await run_ingestion(db, request=request, settings=settings)
