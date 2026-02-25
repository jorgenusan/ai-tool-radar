from fastapi import Depends

from config import Settings, get_settings
from providers.chat_agent import ChatAgentProvider
from providers.classifier_agent import ClassifierAgentProvider
from providers.embeddings import EmbeddingsProvider
from providers.jina import JinaProvider
from providers.og_fallback import OGFallbackProvider
from providers.query_planner import QueryPlannerProvider


def get_embeddings_provider(
    settings: Settings = Depends(get_settings),
) -> EmbeddingsProvider:
    """Dependency factory for EmbeddingsProvider."""
    return EmbeddingsProvider(settings)


def get_chat_agent_provider(
    settings: Settings = Depends(get_settings),
) -> ChatAgentProvider:
    """Dependency factory for ChatAgentProvider."""
    return ChatAgentProvider(settings)


def get_jina_provider(
    settings: Settings = Depends(get_settings),
) -> JinaProvider:
    """Dependency factory for JinaProvider."""
    return JinaProvider(settings)


def get_og_fallback_provider(
    settings: Settings = Depends(get_settings),
) -> OGFallbackProvider:
    """Dependency factory for OGFallbackProvider."""
    return OGFallbackProvider(settings)


def get_classifier_agent_provider(
    settings: Settings = Depends(get_settings),
) -> ClassifierAgentProvider:
    """Dependency factory for ClassifierAgentProvider."""
    return ClassifierAgentProvider(settings)


def get_query_planner_provider(
    settings: Settings = Depends(get_settings),
) -> QueryPlannerProvider:
    """Dependency factory for QueryPlannerProvider."""
    return QueryPlannerProvider(settings)
