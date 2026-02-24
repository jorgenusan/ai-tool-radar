from __future__ import annotations

import json

import litellm

from config import Settings
from exceptions import ProviderError
from models.chat import HybridSearchItem
from prompts import CHAT_SYSTEM_PROMPT


class ChatAgentProvider:
    """LLM-backed chat provider grounded on hybrid search results."""

    def __init__(self, settings: Settings) -> None:
        """Initialize chat provider.

        Args:
            settings: Application settings.
        """
        self._settings = settings
        self.model_name = settings.chat_model
        self.prompt_version = settings.prompt_version

    async def generate_answer(
        self,
        *,
        query: str,
        results: list[HybridSearchItem],
    ) -> str:
        """Generate a grounded answer from the hybrid search shortlist.

        Args:
            query: User query.
            results: Retrieved shortlist from hybrid search.

        Returns:
            LLM-generated grounded answer.

        Raises:
            ProviderError: If the LLM call fails or returns empty content.
        """
        messages = self._build_messages(query=query, results=results)
        try:
            response = await litellm.acompletion(
                model=self._settings.chat_model,
                messages=messages,
                temperature=0.2,
                timeout=self._settings.llm_timeout_seconds,
                num_retries=self._settings.llm_max_retries,
            )
            content = response.choices[0].message.content
        except Exception as exc:
            raise ProviderError(
                "Chat LLM request failed",
                code="chat_llm_request_failed",
            ) from exc

        if not isinstance(content, str) or not content.strip():
            raise ProviderError(
                "Chat LLM returned empty content",
                code="chat_llm_empty_response",
            )
        return content.strip()

    def _build_messages(self, *, query: str, results: list[HybridSearchItem]) -> list[dict[str, str]]:
        """Build the chat messages list.

        Args:
            query: User query.
            results: Retrieved shortlist.

        Returns:
            Messages list for the chat completions call.
        """
        shortlist = [
            {
                "name": item.name,
                "canonical_url": item.canonical_url,
                "short_description": item.short_description,
                "main_categories": item.main_categories,
                "tags": item.tags,
                "confidence_score": item.confidence_score,
                "scores": {
                    "vector": item.vector_score,
                    "text": item.text_score,
                    "hybrid": item.hybrid_score,
                },
            }
            for item in results[:10]
        ]
        user_payload = {
            "query": query,
            "shortlist": shortlist,
            "answer_requirements": [
                "Recommend the best matches first",
                "Explain why using retrieved metadata/scores",
                "Be concise and practical",
            ],
        }
        return [
            {"role": "system", "content": CHAT_SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(user_payload, ensure_ascii=True)},
        ]
