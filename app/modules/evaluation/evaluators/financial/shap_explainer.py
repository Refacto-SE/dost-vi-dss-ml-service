"""
Financial SHAP Explainer
Generates SHAP-based explanations for the financial aspect prediction.
"""

import logging
from pathlib import Path
from typing import Any, Optional


from app.core.config import settings
from app.modules.evaluation.evaluators.base_shap_explainer import BaseShapExplainer
from app.modules.evaluation.utils.shap_factory import get_explainer_for_model

logger = logging.getLogger(__name__)

_MODEL_PATH: Path = (
    settings.trained_models_dir / "aspect_models" / "financial" / "model.pkl"
)


class FinancialShapExplainer(BaseShapExplainer):
    """Produces human-readable explanations from SHAP values for the financial model."""

    def _load_shap_explainer(self) -> Any:
        return get_explainer_for_model(_MODEL_PATH)

    def _shap_aspect_label(self) -> str:
        return "financial aspect quality"

    def _derive_key_insights(
        self, score: float, key_points: Optional[list[str]]
    ) -> str:
        if key_points:
            return "; ".join(key_points)
        if score >= 80:
            return "Strong financial structure with well-balanced funding"
        if score >= 60:
            return "Adequate financial structure with room for improvement"
        return "Financial structure needs significant improvement"

    def _fallback_reasoning(self, score: float) -> str:
        if score >= 80:
            return (
                "The project demonstrates solid financial planning with optimal "
                "funding ratios and comprehensive documentation."
            )
        if score >= 60:
            return (
                "The project shows acceptable financial planning but could benefit "
                "from optimising funding ratios or documentation."
            )
        return (
            "The project requires substantial improvements in funding structure, "
            "equity contribution, or financial documentation."
        )
