from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends

from db.client import get_db
from models.resource import Resource, ResourceUpdate
from services.resource_service import get_resource, update_resource

router = APIRouter(prefix="/resources")


@router.get("/{resource_id}", response_model=Resource)
async def resources_detail(
    resource_id: UUID,
    db: Any = Depends(get_db),
) -> Resource:
    """Return a single resource by ID."""
    return await get_resource(db, resource_id=resource_id)


@router.patch("/{resource_id}", response_model=Resource)
async def resources_update(
    resource_id: UUID,
    payload: ResourceUpdate,
    db: Any = Depends(get_db),
) -> Resource:
    """Update a resource by ID."""
    return await update_resource(db, resource_id=resource_id, payload=payload)
