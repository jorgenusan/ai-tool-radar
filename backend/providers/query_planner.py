from __future__ import annotations

import instructor
import litellm

from config import Settings
from exceptions import ProviderError
from models.chat import QueryPlan
from prompts import QUERY_PLANNER_SYSTEM_PROMPT

_instructor_client = instructor.from_litellm(litellm.acompletion)


class QueryPlannerProvider:
    """LLM-based query planner that extracts structured intent from user queries."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def plan(self, query: str) -> QueryPlan:
        """Analyze a user query and return a structured QueryPlan.

        Args:
            query: Raw user query string.

        Returns:
            QueryPlan with intent, filters, and search parameters.

        Raises:
            ProviderError: If the LLM request fails.
        """
        try:
            result = await _instructor_client.chat.completions.create(
                model=self._settings.query_planner_model,
                response_model=QueryPlan,
                messages=[
                    {"role": "system", "content": QUERY_PLANNER_SYSTEM_PROMPT},
                    {"role": "user", "content": query},
                ],
                temperature=0,
                max_retries=self._settings.llm_max_retries,
                timeout=self._settings.llm_timeout_seconds,
            )
        except Exception as exc:
            raise ProviderError(
                "Query planner LLM request failed",
                code="query_planner_llm_request_failed",
            ) from exc
        return result
