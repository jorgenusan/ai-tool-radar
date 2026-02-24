from __future__ import annotations

from models.resource import Resource


def _stringify_type_specific(resource: Resource) -> list[str]:
    """Build type-specific semantic text fragments."""
    if not resource.type_specific:
        return []

    ts = resource.type_specific
    if resource.resource_type == "paper":
        return [
            ts.get("abstract", ""),
            ts.get("venue", ""),
            ts.get("publisher", ""),
            ts.get("doi", ""),
            ts.get("arxiv_id", ""),
        ]

    if resource.resource_type == "article":
        return [
            ts.get("author_name", ""),
            ts.get("source_name", ""),
            ts.get("article_kind", ""),
            str(ts.get("reading_time_minutes", "")),
        ]

    return []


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
        *_stringify_type_specific(resource),
    ]
    return "\n".join(part for part in parts if part.strip())
