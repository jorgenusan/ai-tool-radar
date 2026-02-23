from __future__ import annotations

from models.resource import Resource


def build_embedded_text(resource: Resource) -> str:
    """Build the canonical text used for semantic indexing.

    Includes all semantically meaningful fields so that queries on type
    ("model", "api"), category, tags, and free-text descriptions all produce
    high similarity scores.
    """
    parts = [
        resource.name,
        resource.resource_type,
        " ".join(resource.main_categories),
        " ".join(resource.subcategories),
        " ".join(resource.tags),
        resource.short_description,
        resource.long_description or "",
        " ".join(resource.use_cases),
        resource.technical_level or "",
        resource.business_model or "",
    ]
    return "\n".join(part for part in parts if part.strip())
