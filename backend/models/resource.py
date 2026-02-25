from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field

ResourceType = Literal[
    "tool",
    "model",
    "api",
    "framework",
    "dataset",
    "paper",
    "article",
    "newsletter",
    "repo",
]

RESOURCE_TYPES: list[str] = [
    "tool",
    "model",
    "api",
    "framework",
    "dataset",
    "paper",
    "article",
    "newsletter",
    "repo",
]

TechnicalLevel = Literal["no-code", "dev", "research"]

BusinessModel = Literal["open-source", "freemium", "paid", "api-pricing"]

MAIN_CATEGORIES: list[str] = [
    "text-generation",
    "image-generation",
    "video-generation",
    "audio-voice",
    "agents",
    "automation",
    "developer-tools",
    "model-hosting-serving",
    "fine-tuning",
    "embeddings-vector-search",
    "evaluation-observability",
    "data-datasets",
    "infra-deployment",
    "prompt-engineering",
    "research",
]

SUBCATEGORIES: list[str] = [
    "chat-assistant",
    "content-marketing",
    "social-media",
    "design-creative",
    "avatar-generation",
    "speech-to-text",
    "text-to-speech",
    "voice-cloning",
    "workflow-builder",
    "multi-step-reasoning",
    "coding-assistant",
    "api-gateway",
    "model-router",
    "lora-finetuning",
    "rag-pipelines",
    "reranking",
    "prompt-testing",
    "llm-evals",
    "monitoring-alerting",
    "dataset-labeling",
    "synthetic-data",
    "gpu-orchestration",
    "ci-cd-ml",
]


class Resource(BaseModel):
    """Internal resource model."""

    id: UUID
    name: str
    normalized_name: str
    canonical_url: str
    domain: str
    resource_type: ResourceType
    main_categories: list[str] = Field(default_factory=list)
    subcategories: list[str] = Field(default_factory=list)
    short_description: str
    long_description: str | None = None
    use_cases: list[str] = Field(default_factory=list)
    technical_level: TechnicalLevel | None = None
    business_model: BusinessModel | None = None
    stack_detected: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    github_url: str | None = None
    status: str = "active"
    confidence_score: float | None = None
    needs_review: bool = False
    review_status: str = "auto_published"
    needs_reembed: bool = False
    taxonomy_version: str = "v1"
    llm_model: str | None = None
    prompt_version: str | None = None
    type_specific: dict[str, Any] | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class ResourceCreate(BaseModel):
    """Payload for resource creation/upsert."""

    name: str
    normalized_name: str
    canonical_url: str
    domain: str
    resource_type: ResourceType
    main_categories: list[str]
    subcategories: list[str] = Field(default_factory=list)
    short_description: str
    long_description: str | None = None
    use_cases: list[str] = Field(default_factory=list)
    technical_level: TechnicalLevel | None = None
    business_model: BusinessModel | None = None
    stack_detected: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    github_url: str | None = None
    confidence_score: float | None = None
    needs_review: bool = False
    review_status: str = "auto_published"
    needs_reembed: bool = False
    taxonomy_version: str = "v1"
    llm_model: str | None = None
    prompt_version: str | None = None


class ResourceUpdate(BaseModel):
    """Patch payload for resource updates."""

    name: str | None = None
    main_categories: list[str] | None = None
    subcategories: list[str] | None = None
    short_description: str | None = None
    long_description: str | None = None
    use_cases: list[str] | None = None
    technical_level: str | None = None
    business_model: str | None = None
    stack_detected: list[str] | None = None
    tags: list[str] | None = None
    status: str | None = None
    needs_review: bool | None = None
    review_status: str | None = None


class ResourceSourceCreate(BaseModel):
    """Payload for resource source creation."""

    resource_id: UUID
    source_url: str
    source_type: str = "manual"
    source_title: str | None = None
    is_primary: bool = False


class ResourceListResponse(BaseModel):
    """Paginated response for resource listings."""

    items: list[Resource] = Field(default_factory=list)
    total: int = 0
    limit: int
    offset: int
