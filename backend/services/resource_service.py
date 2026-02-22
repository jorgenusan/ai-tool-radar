from __future__ import annotations

from uuid import UUID

from supabase import AsyncClient

from backend.crud.resource import resource as resource_crud
from backend.exceptions import NotFoundError
from backend.models.resource import Resource, ResourceListResponse, ResourceUpdate


async def list_resources(
    db: AsyncClient,
    *,
    main_category: str | None,
    business_model: str | None,
    technical_level: str | None,
    offset: int,
    limit: int,
) -> ResourceListResponse:
    """List resources with filters and pagination."""
    items, total = await resource_crud.get_multi(
        db,
        main_category=main_category,
        business_model=business_model,
        technical_level=technical_level,
        offset=offset,
        limit=limit,
    )
    return ResourceListResponse(items=items, total=total, limit=limit, offset=offset)


async def get_resource(db: AsyncClient, *, resource_id: UUID) -> Resource:
    """Return a resource or raise not found."""
    resource = await resource_crud.get(db, resource_id)
    if resource is None:
        raise NotFoundError("Resource not found", code="resource_not_found")
    return resource


async def update_resource(
    db: AsyncClient,
    *,
    resource_id: UUID,
    payload: ResourceUpdate,
) -> Resource:
    """Update a resource after validating existence."""
    existing = await resource_crud.get(db, resource_id)
    if existing is None:
        raise NotFoundError("Resource not found", code="resource_not_found")
    return await resource_crud.update(db, resource_id, payload)
