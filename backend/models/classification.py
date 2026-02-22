from __future__ import annotations

from pydantic import BaseModel, Field


class ClassificationResult(BaseModel):
    """Structured classification result for an ingested resource."""

    name: str
    normalized_name: str
    resource_type: str = "tool"
    main_categories: list[str] = Field(default_factory=list)
    subcategories: list[str] = Field(default_factory=list)
    short_description: str
    long_description: str | None = None
    use_cases: list[str] = Field(default_factory=list)
    technical_level: str | None = None
    business_model: str | None = None
    stack_detected: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    logo_url: str | None = None
    github_url: str | None = None
    confidence_score: float = 0.5
    is_duplicate: bool = False
    duplicate_of_name: str | None = None


class ClassificationProviderResult(BaseModel):
    """Classification provider response with execution metadata."""

    result: ClassificationResult
    model_name: str
    prompt_version: str = "v1"
