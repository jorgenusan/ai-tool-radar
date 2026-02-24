from __future__ import annotations

import litellm

from config import Settings
from exceptions import ProviderError


class EmbeddingsProvider:
    """Generate embeddings for text inputs."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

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
            ProviderError: If the provider request fails.
        """
        try:
            response = await litellm.aembedding(
                model=self._settings.embedding_model,
                input=text,
                timeout=self._settings.embeddings_timeout_seconds,
                num_retries=self._settings.embeddings_max_retries,
            )
            return response.data[0]["embedding"]
        except Exception as exc:
            raise ProviderError(
                "Embeddings request failed",
                code="embeddings_request_failed",
            ) from exc
