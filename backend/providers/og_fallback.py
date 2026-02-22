from __future__ import annotations

import re

import httpx

from backend.config import Settings
from backend.exceptions import ProviderError

OG_TAG_PATTERN = re.compile(
    r'<meta[^>]+property=["\']og:(?P<key>[^"\']+)["\'][^>]+content=["\'](?P<value>[^"\']*)["\']',
    re.IGNORECASE,
)
TITLE_PATTERN = re.compile(r"<title>(?P<title>.*?)</title>", re.IGNORECASE | re.DOTALL)


class OGFallbackProvider:
    """Fetch basic page metadata when main scraping fails."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def fetch_metadata_text(self, url: str) -> str:
        """Fetch and normalize basic metadata text from page HTML.

        Args:
            url: URL to fetch.

        Returns:
            Concatenated metadata text for fallback classification.

        Raises:
            ProviderError: If the request fails or no useful metadata is found.
        """
        timeout = httpx.Timeout(self._settings.jina_timeout_seconds)
        try:
            async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
                response = await client.get(url)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise ProviderError("OG fallback request failed", code="og_request_failed") from exc

        html = response.text
        og_data = {
            match.group("key"): match.group("value").strip()
            for match in OG_TAG_PATTERN.finditer(html)
        }
        title_match = TITLE_PATTERN.search(html)
        title = title_match.group("title").strip() if title_match else ""

        parts = [
            og_data.get("title") or title,
            og_data.get("description", ""),
            og_data.get("site_name", ""),
            og_data.get("type", ""),
            url,
        ]
        text = "\n".join(part for part in parts if part)
        if not text.strip():
            raise ProviderError("OG fallback returned no usable metadata", code="og_empty_content")
        return text
