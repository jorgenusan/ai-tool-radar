from __future__ import annotations

from providers.jina import JinaProvider
from providers.og_fallback import OGFallbackProvider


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
        return content, True
    except Exception:
        content = await og_fallback.fetch_metadata_text(canonical_url)
        return content, False
