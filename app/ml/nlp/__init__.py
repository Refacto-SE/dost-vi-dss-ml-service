"""NLP Pipeline module with lazy exports for optional dependencies."""

from typing import Any

__all__ = ["NLPPipeline", "BERTIntegration"]


def __getattr__(name: str) -> Any:
    """Resolve exports lazily to avoid importing optional runtimes at package load."""
    if name == "NLPPipeline":
        from app.ml.nlp.nlp_pipeline import NLPPipeline

        return NLPPipeline

    if name == "BERTIntegration":
        from app.ml.nlp.bert.integration import BERTIntegration

        return BERTIntegration

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
