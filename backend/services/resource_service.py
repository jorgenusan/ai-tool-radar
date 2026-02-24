from __future__ import annotations

from uuid import UUID

from supabase import AsyncClient

from crud.resource_article import resource_article as resource_article_crud
from crud.resource_paper import resource_paper as resource_paper_crud
from crud.resource import resource as resource_crud
from exceptions import NotFoundError
from models.resource import Resource, ResourceListResponse, ResourceUpdate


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
    type_specific: dict | None = None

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
