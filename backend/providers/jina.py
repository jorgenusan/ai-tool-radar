from __future__ import annotations

import httpx

from backend.config import Settings
from backend.exceptions import ProviderError


class JinaProvider:
    """Fetch cleaned page content using Jina Reader."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def fetch_markdown(self, url: str) -> str:
        """Fetch normalized markdown/text content for a URL.

        Args:
            url: Canonical URL to scrape.

        Returns:
            Cleaned page content returned by Jina Reader.

        Raises:
            ProviderError: If the request fails or the response is empty.
        """
        reader_url = f"https://r.jina.ai/http://{url.removeprefix('https://').removeprefix('http://')}"
        headers: dict[str, str] = {}
        if self._settings.jina_api_key:
            headers["Authorization"] = f"Bearer {self._settings.jina_api_key}"

        timeout = httpx.Timeout(self._settings.jina_timeout_seconds)
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.get(reader_url, headers=headers)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise ProviderError("Jina scraping request failed", code="jina_request_failed") from exc

        content = response.text.strip()
        if not content:
            raise ProviderError("Jina scraping returned empty content", code="jina_empty_content")
        return content
