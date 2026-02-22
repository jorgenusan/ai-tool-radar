from __future__ import annotations

import hashlib
from dataclasses import dataclass

import httpx

from backend.config import Settings
from backend.exceptions import ProviderError

EMBEDDING_DIMENSION = 1536


@dataclass(frozen=True)
class EmbeddingModelConfig:
    """Parsed embedding model configuration."""

    provider: str
    model: str


class EmbeddingsProvider:
    """Generate embeddings for text inputs."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._model_config = self._parse_model_name(settings.embedding_model)

    @property
    def model_name(self) -> str:
        """Return configured embedding model name."""
        return self._settings.embedding_model

    async def embed_text(self, text: str) -> list[float]:
        """Generate an embedding for a text input.

        Args:
            text: Input text to embed.

        Returns:
            Embedding vector as a list of floats.

        Raises:
            ProviderError: If the provider fails and stub fallback is disabled.
        """
        if self._model_config.provider == "openai" and self._settings.openai_api_key:
            return await self._embed_with_openai(text, self._model_config.model)

        if self._settings.allow_stub_embeddings_fallback:
            return self._embed_with_stub(text)

        raise ProviderError(
            "Embedding provider is not configured",
            code="embedding_provider_not_configured",
        )

    def _parse_model_name(self, model_name: str) -> EmbeddingModelConfig:
        """Parse provider:model format into structured config.

        Args:
            model_name: Model string in provider:model format.

        Returns:
            Parsed embedding model configuration.

        Raises:
            ProviderError: If the model format is invalid.
        """
        if ":" not in model_name:
            raise ProviderError(
                "Embedding model must use provider:model format",
                code="invalid_embedding_model_format",
            )
        provider, model = model_name.split(":", maxsplit=1)
        if not provider or not model:
            raise ProviderError(
                "Embedding model must use provider:model format",
                code="invalid_embedding_model_format",
            )
        return EmbeddingModelConfig(provider=provider, model=model)

    async def _embed_with_openai(self, text: str, model: str) -> list[float]:
        """Generate an embedding using the OpenAI embeddings API.

        Args:
            text: Input text to embed.
            model: OpenAI embedding model name.

        Returns:
            Embedding vector as a list of floats.

        Raises:
            ProviderError: If the OpenAI request fails or returns invalid data.
        """
        timeout = httpx.Timeout(self._settings.embeddings_timeout_seconds)
        headers = {
            "Authorization": f"Bearer {self._settings.openai_api_key}",
            "Content-Type": "application/json",
        }
        payload = {"model": model, "input": text}

        max_attempts = max(self._settings.embeddings_max_retries, 0) + 1
        last_error: Exception | None = None
        response: httpx.Response | None = None
        for _attempt in range(max_attempts):
            try:
                async with httpx.AsyncClient(timeout=timeout) as client:
                    response = await client.post(
                        "https://api.openai.com/v1/embeddings",
                        headers=headers,
                        json=payload,
                    )
                response.raise_for_status()
                break
            except httpx.HTTPError as exc:
                last_error = exc
                response = None
        if response is None:
            raise ProviderError(
                "OpenAI embeddings request failed",
                code="openai_embeddings_error",
            ) from last_error

        body = response.json()
        data = body.get("data")
        if not data or not isinstance(data, list):
            raise ProviderError(
                "OpenAI embeddings response missing data",
                code="openai_embeddings_invalid",
            )

        embedding = data[0].get("embedding")
        if not embedding or not isinstance(embedding, list):
            raise ProviderError(
                "OpenAI embeddings response missing embedding",
                code="openai_embeddings_invalid",
            )
        return [float(value) for value in embedding]

    def _embed_with_stub(self, text: str) -> list[float]:
        """Return a deterministic placeholder embedding for local development.

        Args:
            text: Input text to embed.

        Returns:
            Deterministic embedding vector with the configured dimension.
        """
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        values: list[float] = []
        while len(values) < EMBEDDING_DIMENSION:
            for byte in digest:
                values.append((byte / 255.0) * 2 - 1)
                if len(values) == EMBEDDING_DIMENSION:
                    break
        return values
