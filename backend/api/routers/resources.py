from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from crud.resource import resource as resource_crud
from db.client import get_db
from models.resource import Resource, ResourceUpdate

router = APIRouter(prefix="/resources")


@router.get("/{resource_id}", response_model=Resource)
async def resources_detail(
    resource_id: UUID,
    db: Any = Depends(get_db),
) -> Resource:
    """Return a single resource by ID."""
    return await resource_crud.get_detail(db, resource_id)


@router.patch("/{resource_id}", response_model=Resource)
async def resources_update(
    resource_id: UUID,
    payload: ResourceUpdate,
    db: Any = Depends(get_db),
) -> Resource:
    """Update a resource by ID."""
    return await resource_crud.update(db, resource_id, payload)


@router.delete("/{resource_id}", status_code=status.HTTP_204_NO_CONTENT)
async def resources_delete(
    resource_id: UUID,
    db: Any = Depends(get_db),
) -> Response:
    """Delete a resource by ID."""
    await resource_crud.delete(db, resource_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
