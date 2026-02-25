from __future__ import annotations

from urllib.parse import urlparse

from exceptions import ProviderError
from providers.jina import JinaProvider
from providers.og_fallback import OGFallbackProvider


def _is_github_repository_404_page(url: str, content: str) -> bool:
    """Detect GitHub repository URLs that resolve to a GitHub 404 page."""
    parsed = urlparse(url)
    if parsed.netloc not in {"github.com", "www.github.com"}:
        return False

    # Repository paths look like /owner/repo[/...]
    path_parts = [part for part in parsed.path.split("/") if part]
    if len(path_parts) < 2:
        return False

    normalized_content = content.lower()
    return "page not found" in normalized_content and "github" in normalized_content


def _validate_fetched_content(url: str, content: str) -> None:
    """Reject known invalid pages that can still return text content."""
    if _is_github_repository_404_page(url, content):
        raise ProviderError(
            "GitHub repository URL returned a 404 page",
            code="github_repository_not_found",
        )


async def fetch_content(
    canonical_url: str,
    *,
    jina: JinaProvider,
    og_fallback: OGFallbackProvider,
) -> tuple[str, bool]:
    """Fetch page content, falling back from Jina to OG metadata.

    Returns:
        (content, used_jina) — used_jina is True if Jina succeeded.

    Raises:
        Exception: propagated from og_fallback if both providers fail.
    """
    try:
        content = await jina.fetch_markdown(canonical_url)
        _validate_fetched_content(canonical_url, content)
        return content, True
    except Exception:
        content = await og_fallback.fetch_metadata_text(canonical_url)
        _validate_fetched_content(canonical_url, content)
        return content, False
