from __future__ import annotations

import hashlib

from app.core.config import Settings

EMBEDDING_DIMENSION = 1536


class EmbeddingsProvider:
    """Generate embeddings for text inputs."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @property
    def model_name(self) -> str:
        """Return configured embedding model name."""
        return self._settings.embedding_model

    async def embed_text(self, text: str) -> list[float]:
        """Return a deterministic placeholder embedding for local development."""
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        values: list[float] = []
        while len(values) < EMBEDDING_DIMENSION:
            for byte in digest:
                values.append((byte / 255.0) * 2 - 1)
                if len(values) == EMBEDDING_DIMENSION:
                    break
        return values

