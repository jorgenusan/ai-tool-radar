from __future__ import annotations

from backend.models.resource import Resource


def build_embedded_text(resource: Resource) -> str:
    """Build the canonical text used for semantic indexing."""
    parts = [
        resource.name,
        " ".join(resource.main_categories),
        resource.short_description,
        " ".join(resource.use_cases),
    ]
    return "\n".join(part for part in parts if part.strip())

