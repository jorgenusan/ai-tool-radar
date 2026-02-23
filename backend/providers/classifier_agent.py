from __future__ import annotations

import json

import httpx

from backend.config import Settings
from backend.exceptions import ProviderError
from backend.models.classification import ClassificationProviderResult, ClassificationResult

CLASSIFIER_PROMPT_VERSION = "v2"

CLASSIFIER_SYSTEM_PROMPT = """You are an AI resource catalog classifier.
Classify a single AI-related URL into a structured catalog record.

Rules:
- Return valid JSON only.
- Be concise and factual.
- Use `resource_type` = \"tool\" unless content clearly indicates model, dataset,
  paper, API, or repository.
- `normalized_name` must be lowercase kebab-case.
- `main_categories` should contain 1-3 categories.
- `use_cases` should contain 1-3 short capability statements.
- `confidence_score` must be a float between 0 and 1.
- Mark duplicates only when the normalized name clearly matches an existing name list.
- If duplicate, set `duplicate_of_name` to the matching normalized name.
"""


class ClassifierAgentProvider:
    """LLM-based structured classification provider."""

    prompt_version = CLASSIFIER_PROMPT_VERSION

    def __init__(self, settings: Settings) -> None:
        """Initialize classifier provider.

        Args:
            settings: Application settings.
        """
        self._settings = settings
        self.model_name = settings.openai_classifier_model

    async def classify(
        self,
        *,
        url: str,
        content: str,
        existing_names: list[str],
    ) -> ClassificationProviderResult:
        """Classify a resource with an LLM and validate structured output.

        Args:
            url: Canonical resource URL.
            content: Extracted content for classification.
            existing_names: Existing normalized names for duplicate detection.

        Returns:
            Structured classification result plus execution metadata.

        Raises:
            ProviderError: If the LLM request fails or returns invalid output.
        """
        if not self._settings.openai_api_key:
            raise ProviderError(
                "OPENAI_API_KEY is required for classification",
                code="classifier_provider_not_configured",
            )

        payload = self._build_payload(url=url, content=content, existing_names=existing_names)
        raw_content = await self._call_openai(payload)
        result = self._parse_classification(raw_content)
        return ClassificationProviderResult(
            result=result,
            model_name=f"openai:{self.model_name}",
            prompt_version=self.prompt_version,
        )

    def _build_payload(
        self,
        *,
        url: str,
        content: str,
        existing_names: list[str],
    ) -> dict[str, object]:
        """Build chat-completions request payload.

        Args:
            url: Canonical resource URL.
            content: Extracted content text.
            existing_names: Existing normalized names.

        Returns:
            JSON payload for OpenAI chat completions.
        """
        user_payload = {
            "url": url,
            "existing_names": existing_names[:500],
            "content": content[:16000],
            "required_fields": {
                "name": "string",
                "normalized_name": "string kebab-case",
                "resource_type": "string",
                "main_categories": ["string"],
                "subcategories": ["string"],
                "short_description": "string max 220 chars",
                "long_description": "string or null",
                "use_cases": ["string"],
                "technical_level": "string or null",
                "business_model": "string or null",
                "stack_detected": ["string"],
                "tags": ["string"],
                "logo_url": "string or null",
                "github_url": "string or null",
                "confidence_score": "float 0..1",
                "is_duplicate": "boolean",
                "duplicate_of_name": "string or null",
            },
        }
        return {
            "model": self.model_name,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": CLASSIFIER_SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(user_payload, ensure_ascii=True)},
            ],
        }

    async def _call_openai(self, payload: dict[str, object]) -> str:
        """Call OpenAI chat completions API.

        Args:
            payload: Chat completions payload.

        Returns:
            Raw JSON string content returned by the model.

        Raises:
            ProviderError: If the API call fails or content is missing.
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
                "Classifier LLM request failed",
                code="classifier_llm_request_failed",
            ) from last_error

        body = response.json()
        try:
            message = body["choices"][0]["message"]
            content = message["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError(
                "Classifier LLM response is invalid",
                code="classifier_llm_invalid_response",
            ) from exc
        if not isinstance(content, str) or not content.strip():
            raise ProviderError(
                "Classifier LLM returned empty content",
                code="classifier_llm_empty_response",
            )
        return content

    def _parse_classification(self, raw_content: str) -> ClassificationResult:
        """Parse and validate model JSON output.

        Args:
            raw_content: Raw JSON string returned by the model.

        Returns:
            Validated classification result.

        Raises:
            ProviderError: If JSON parsing or validation fails.
        """
        try:
            data = json.loads(raw_content)
        except json.JSONDecodeError as exc:
            raise ProviderError(
                "Classifier LLM returned invalid JSON",
                code="classifier_llm_invalid_json",
            ) from exc
        try:
            result = ClassificationResult.model_validate(data)
        except Exception as exc:
            raise ProviderError(
                "Classifier LLM JSON failed schema validation",
                code="classifier_llm_schema_invalid",
            ) from exc
        return result
