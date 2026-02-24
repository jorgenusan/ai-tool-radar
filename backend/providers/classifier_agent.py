from __future__ import annotations

import json

import instructor
import litellm

from config import Settings
from exceptions import ProviderError
from models.classification import ClassificationProviderResult, ClassificationResult
from prompts import CLASSIFIER_SYSTEM_PROMPT

_instructor_client = instructor.from_litellm(litellm.acompletion)


class ClassifierAgentProvider:
    """LLM-based structured classification provider."""

    def __init__(self, settings: Settings) -> None:
        """Initialize classifier provider.

        Args:
            settings: Application settings.
        """
        self._settings = settings
        self.model_name = settings.classifier_model
        self.prompt_version = settings.prompt_version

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
        messages = self._build_messages(url=url, content=content, existing_names=existing_names)
        try:
            result = await _instructor_client.chat.completions.create(
                model=self._settings.classifier_model,
                response_model=ClassificationResult,
                messages=messages,
                temperature=0,
                max_retries=3,
                timeout=self._settings.llm_timeout_seconds,
            )
        except Exception as exc:
            raise ProviderError(
                "Classifier LLM request failed",
                code="classifier_llm_request_failed",
            ) from exc

        return ClassificationProviderResult(
            result=result,
            model_name=self._settings.classifier_model,
            prompt_version=self.prompt_version,
        )

    def _build_messages(
        self,
        *,
        url: str,
        content: str,
        existing_names: list[str],
    ) -> list[dict[str, str]]:
        """Build chat messages for the classification request.

        Args:
            url: Canonical resource URL.
            content: Extracted content text.
            existing_names: Existing normalized names.

        Returns:
            Messages list for the chat completions call.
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
                "github_url": "string or null",
                "abstract": "string or null (paper)",
                "publication_date": "YYYY-MM-DD string or null (paper)",
                "venue": "string or null (paper)",
                "publisher": "string or null (paper)",
                "doi": "string or null (paper)",
                "arxiv_id": "string or null (paper)",
                "pdf_url": "string or null (paper)",
                "peer_reviewed": "boolean or null (paper)",
                "author_name": "string or null (article)",
                "published_at": "ISO datetime string or null (article)",
                "source_name": "string or null (article)",
                "article_kind": "string or null (article)",
                "reading_time_minutes": "integer or null (article)",
                "paywalled": "boolean or null (article)",
                "verbalized_score": "float 0..1 — see confidence rubric in system prompt",
                "is_duplicate": "boolean",
                "duplicate_of_name": "string or null",
            },
        }
        return [
            {"role": "system", "content": CLASSIFIER_SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(user_payload, ensure_ascii=True)},
        ]
