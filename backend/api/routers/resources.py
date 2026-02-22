from uuid import UUID

from fastapi import APIRouter, Depends, Query
from supabase import AsyncClient

from backend.db.client import get_db
from backend.models.resource import Resource, ResourceListResponse, ResourceUpdate
from backend.services.resource_service import get_resource, list_resources, update_resource

router = APIRouter(prefix="/resources")


@router.get("", response_model=ResourceListResponse)
async def resources_list(
    db: AsyncClient = Depends(get_db),
    main_category: str | None = Query(default=None),
    business_model: str | None = Query(default=None),
    technical_level: str | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> ResourceListResponse:
    """List resources with basic filters and pagination."""
    return await list_resources(
        db,
        main_category=main_category,
        business_model=business_model,
        technical_level=technical_level,
        offset=offset,
        limit=limit,
    )


@router.get("/{resource_id}", response_model=Resource)
async def resources_detail(
    resource_id: UUID,
    db: AsyncClient = Depends(get_db),
) -> Resource:
    """Return a single resource by ID."""
    return await get_resource(db, resource_id=resource_id)


@router.patch("/{resource_id}", response_model=Resource)
async def resources_update(
    resource_id: UUID,
    payload: ResourceUpdate,
    db: AsyncClient = Depends(get_db),
) -> Resource:
    """Update a resource by ID."""
    return await update_resource(db, resource_id=resource_id, payload=payload)
