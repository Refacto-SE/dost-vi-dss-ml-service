"""
Technical SHAP Explainer
Generates SHAP-based explanations for the technical aspect prediction.
"""

import logging
from pathlib import Path
from typing import Any, Optional


from app.core.config import settings
from app.modules.evaluation.evaluators.base_shap_explainer import BaseShapExplainer
from app.modules.evaluation.utils.shap_factory import get_explainer_for_model

logger = logging.getLogger(__name__)

_MODEL_PATH: Path = (
    settings.trained_models_dir / "aspect_models" / "technological" / "model.pkl"
)


class TechnicalShapExplainer(BaseShapExplainer):
    """Produces human-readable explanations from SHAP values for the technical model."""

    def _load_shap_explainer(self) -> Any:
        return get_explainer_for_model(_MODEL_PATH)

    def _shap_aspect_label(self) -> str:
        return "technical aspect quality"

    def _derive_key_insights(
        self, score: float, key_points: Optional[list[str]]
    ) -> str:
        if key_points:
            return "; ".join(key_points)
        if score >= 80:
            return "Strong technical approach with clear feasibility"
        if score >= 60:
            return "Adequate technical approach with room for improvement"
        return "Technical approach needs significant development"

    def _fallback_reasoning(self, score: float) -> str:
        if score >= 80:
            return (
                "The proposal demonstrates thorough technical planning, clear "
                "specifications, and a well-defined implementation approach."
            )
        if score >= 60:
            return (
                "The proposal includes basic technical elements but could benefit "
                "from more detailed specifications and methodology."
            )
        return (
            "The proposal lacks comprehensive technical planning and detailed "
            "specifications necessary for successful implementation."
        )
