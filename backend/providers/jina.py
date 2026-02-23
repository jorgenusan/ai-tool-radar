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
        reader_url = (
            f"https://r.jina.ai/http://{url.removeprefix('https://').removeprefix('http://')}"
        )
        headers: dict[str, str] = {}
        if self._settings.jina_api_key:
            headers["Authorization"] = f"Bearer {self._settings.jina_api_key}"

        timeout = httpx.Timeout(self._settings.jina_timeout_seconds)
        max_attempts = max(self._settings.jina_max_retries, 0) + 1
        last_error: Exception | None = None
        response: httpx.Response | None = None
        for _attempt in range(max_attempts):
            try:
                async with httpx.AsyncClient(timeout=timeout) as client:
                    response = await client.get(reader_url, headers=headers)
                response.raise_for_status()
                break
            except httpx.HTTPError as exc:
                last_error = exc
                response = None
        if response is None:
            raise ProviderError(
                "Jina scraping request failed",
                code="jina_request_failed",
            ) from last_error

        content = response.text.strip()
        if not content:
            raise ProviderError("Jina scraping returned empty content", code="jina_empty_content")
        return content
