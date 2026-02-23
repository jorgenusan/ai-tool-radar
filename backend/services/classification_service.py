from __future__ import annotations

from backend.models.classification import ClassificationProviderResult
from backend.providers.classifier_agent import ClassifierAgentProvider


async def classify_resource(
    *,
    url: str,
    content: str,
    existing_names: list[str],
    provider: ClassifierAgentProvider,
) -> ClassificationProviderResult:
    """Classify a resource using the configured provider.

    Args:
        url: Canonical URL for the resource.
        content: Extracted content or fallback metadata text.
        existing_names: Existing normalized names for duplicate detection.
        provider: Classification provider.

    Returns:
        Structured classification provider result.
    """
    return await provider.classify(
        url=url,
        content=content,
        existing_names=existing_names,
    )
