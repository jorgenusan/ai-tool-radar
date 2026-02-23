from __future__ import annotations

import json

import httpx

from backend.config import Settings
from backend.exceptions import ProviderError
from backend.models.chat import HybridSearchItem

CHAT_PROMPT_VERSION = "v1"

CHAT_SYSTEM_PROMPT = """You are an AI tooling analyst assistant.
You must answer using only the retrieved resource shortlist provided by the backend.

Rules:
- Do not invent tools that are not in the shortlist.
- If the shortlist is empty, say no matching resources were found and ask a clarifying question.
- Give concise recommendations with concrete reasons tied to the retrieved fields.
- Mention resource names exactly as provided.
- Prefer technical clarity over marketing language.
"""


class ChatAgentProvider:
    """LLM-backed chat provider grounded on hybrid search results."""

    prompt_version = CHAT_PROMPT_VERSION

    def __init__(self, settings: Settings) -> None:
        """Initialize chat provider.

        Args:
            settings: Application settings.
        """
        self._settings = settings
        self.model_name = settings.openai_chat_model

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
        if not self._settings.openai_api_key:
            raise ProviderError(
                "OPENAI_API_KEY is required for chat",
                code="chat_provider_not_configured",
            )

        payload = self._build_payload(query=query, results=results)
        return await self._call_openai(payload)

    def _build_payload(self, *, query: str, results: list[HybridSearchItem]) -> dict[str, object]:
        """Build the OpenAI chat payload.

        Args:
            query: User query.
            results: Retrieved shortlist.

        Returns:
            OpenAI chat-completions payload.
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
        return {
            "model": self.model_name,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": CHAT_SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(user_payload, ensure_ascii=True)},
            ],
        }

    async def _call_openai(self, payload: dict[str, object]) -> str:
        """Call OpenAI chat completions API and return text content.

        Args:
            payload: Chat-completions payload.

        Returns:
            Response text.

        Raises:
            ProviderError: If the call fails or response content is invalid.
        """
        timeout = httpx.Timeout(self._settings.llm_timeout_seconds)
        headers = {
            "Authorization": f"Bearer {self._settings.openai_api_key}",
            "Content-Type": "application/json",
        }
        response: httpx.Response | None = None
        last_error: Exception | None = None
        attempts = max(self._settings.llm_max_retries, 0) + 1

        for _attempt in range(attempts):
            try:
                async with httpx.AsyncClient(timeout=timeout) as client:
                    response = await client.post(
                        "https://api.openai.com/v1/chat/completions",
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
                "Chat LLM request failed",
                code="chat_llm_request_failed",
            ) from last_error

        body = response.json()
        try:
            message = body["choices"][0]["message"]
            content = message["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError(
                "Chat LLM response is invalid",
                code="chat_llm_invalid_response",
            ) from exc
        if not isinstance(content, str) or not content.strip():
            raise ProviderError(
                "Chat LLM returned empty content",
                code="chat_llm_empty_response",
            )
        return content.strip()
