from __future__ import annotations

from urllib.parse import urlparse

from backend.models.classification import ClassificationProviderResult, ClassificationResult


class ClassifierAgentProvider:
    """Structured classification provider (stub baseline)."""

    model_name = "stub:classifier-v1"
    prompt_version = "v1"

    async def classify(
        self,
        *,
        url: str,
        content: str,
        existing_names: list[str],
    ) -> ClassificationProviderResult:
        """Classify a resource from URL and extracted content.

        Args:
            url: Canonical URL for the resource.
            content: Extracted page content or fallback metadata.
            existing_names: Known normalized names for duplicate heuristics.

        Returns:
            Structured classification provider result.
        """
        parsed = urlparse(url)
        domain = parsed.netloc.replace("www.", "")
        raw_name = self._guess_name(domain=domain, content=content)
        normalized_name = self._normalize_name(raw_name)
        is_duplicate = normalized_name in set(existing_names)

        main_category = self._guess_main_category(content)
        short_description = self._build_short_description(content)
        result = ClassificationResult(
            name=raw_name,
            normalized_name=normalized_name,
            resource_type="tool",
            main_categories=[main_category],
            short_description=short_description,
            long_description=short_description,
            use_cases=self._guess_use_cases(content),
            technical_level=self._guess_technical_level(content),
            business_model=self._guess_business_model(content),
            tags=self._guess_tags(content),
            confidence_score=0.55 if not is_duplicate else 0.9,
            is_duplicate=is_duplicate,
            duplicate_of_name=normalized_name if is_duplicate else None,
        )
        return ClassificationProviderResult(
            result=result,
            model_name=self.model_name,
            prompt_version=self.prompt_version,
        )

    def _guess_name(self, *, domain: str, content: str) -> str:
        lines = [line.strip() for line in content.splitlines() if line.strip()]
        if lines:
            first_line = lines[0]
            if 2 <= len(first_line) <= 80:
                return first_line[:80]
        return domain.split(".")[0].replace("-", " ").title()

    def _normalize_name(self, value: str) -> str:
        return "-".join(value.lower().split())

    def _guess_main_category(self, content: str) -> str:
        lowered = content.lower()
        if "agent" in lowered:
            return "agents"
        if "automation" in lowered:
            return "automation"
        if "api" in lowered or "sdk" in lowered:
            return "developer-tools"
        return "productivity"

    def _build_short_description(self, content: str) -> str:
        stripped = " ".join(content.split())
        return stripped[:220] if stripped else "AI resource discovered from URL ingestion."

    def _guess_use_cases(self, content: str) -> list[str]:
        lowered = content.lower()
        use_cases: list[str] = []
        if "automation" in lowered:
            use_cases.append("Automate repetitive workflows")
        if "agent" in lowered:
            use_cases.append("Build or run AI agents")
        if "api" in lowered:
            use_cases.append("Integrate AI capabilities into apps")
        if not use_cases:
            use_cases.append("Discover and evaluate AI tooling")
        return use_cases[:3]

    def _guess_technical_level(self, content: str) -> str:
        lowered = content.lower()
        if "api" in lowered or "sdk" in lowered or "developer" in lowered:
            return "dev"
        return "no-code"

    def _guess_business_model(self, content: str) -> str:
        lowered = content.lower()
        if "open source" in lowered:
            return "open-source"
        if "free" in lowered and "paid" in lowered:
            return "freemium"
        return "paid"

    def _guess_tags(self, content: str) -> list[str]:
        lowered = content.lower()
        tags: list[str] = []
        for token in ("agent", "automation", "api", "chat", "workflow", "developer"):
            if token in lowered:
                tags.append(token)
        if not tags:
            tags.append("ai-tool")
        return tags[:10]
