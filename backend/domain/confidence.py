from __future__ import annotations

from dataclasses import dataclass

from models.classification import ClassificationResult

# Must stay in sync with the taxonomy defined in prompts.py
_ALLOWED_MAIN_CATEGORIES: frozenset[str] = frozenset(
    {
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
    }
)

# Deterministic sub-signal weights (must sum to 1.0)
_DET_WEIGHTS: dict[str, float] = {
    "source_quality": 0.25,
    "content_richness": 0.15,
    "optional_fields": 0.25,
    "taxonomy_valid": 0.20,
    "description_quality": 0.15,
}

# Ensemble weights: deterministic is the anchor, verbalized is a calibration nudge
_ENSEMBLE_WEIGHTS: dict[str, float] = {
    "deterministic": 0.65,
    "verbalized": 0.35,
}


@dataclass(frozen=True)
class ConfidenceSignals:
    """Individual signals that compose the final confidence score."""

    deterministic_score: float
    verbalized_score: float | None


@dataclass(frozen=True)
class ConfidenceResult:
    """Final confidence score with full traceability."""

    final_score: float
    signals: ConfidenceSignals
    method: str  # "ensemble" | "deterministic_only"


def compute_confidence(
    *,
    result: ClassificationResult,
    content: str,
    used_jina: bool,
) -> ConfidenceResult:
    """Compute a calibrated confidence score for a classification result.

    Combines a deterministic signal (always available) with a verbalized
    signal from the LLM (when present). Deterministic signals are the
    primary anchor; the verbalized score acts as a calibration nudge.

    Args:
        result: Structured classification output from the LLM.
        content: Raw scraped content used for classification.
        used_jina: True if content was fetched via Jina (richer), False for OG fallback.

    Returns:
        ConfidenceResult with final score, individual signals, and method label.
    """
    det = _deterministic_score(result=result, content=content, used_jina=used_jina)
    verbalized = result.verbalized_score
    signals = ConfidenceSignals(deterministic_score=det, verbalized_score=verbalized)

    if verbalized is not None:
        raw = (
            _ENSEMBLE_WEIGHTS["deterministic"] * det
            + _ENSEMBLE_WEIGHTS["verbalized"] * verbalized
        )
        method = "ensemble"
    else:
        raw = det
        method = "deterministic_only"

    return ConfidenceResult(
        final_score=round(max(0.0, min(1.0, raw)), 4),
        signals=signals,
        method=method,
    )


def _deterministic_score(
    *,
    result: ClassificationResult,
    content: str,
    used_jina: bool,
) -> float:
    scores = {
        "source_quality": 1.0 if used_jina else 0.45,
        "content_richness": min(len(content) / 5000, 1.0),
        "optional_fields": _optional_fields_pct(result),
        "taxonomy_valid": _taxonomy_valid(result.main_categories),
        "description_quality": min(len(result.short_description or "") / 80, 1.0),
    }
    return sum(_DET_WEIGHTS[k] * v for k, v in scores.items())


def _optional_fields_pct(result: ClassificationResult) -> float:
    checks = [
        bool(result.github_url),
        bool(result.long_description),
        bool(result.use_cases),
        bool(result.technical_level),
        bool(result.business_model),
    ]
    return sum(checks) / len(checks)


def _taxonomy_valid(categories: list[str]) -> float:
    if not categories:
        return 0.0
    valid = sum(1 for c in categories if c in _ALLOWED_MAIN_CATEGORIES)
    return valid / len(categories)
