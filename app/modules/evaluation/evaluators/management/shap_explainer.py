"""
Management SHAP Explainer
Generates SHAP-based explanations for the management aspect prediction.
"""

import logging
from pathlib import Path
from typing import Any, Optional


from app.core.config import settings
from app.modules.evaluation.evaluators.base_shap_explainer import BaseShapExplainer
from app.modules.evaluation.utils.shap_factory import get_explainer_for_model

logger = logging.getLogger(__name__)

_MODEL_PATH: Path = (
    settings.trained_models_dir / "aspect_models" / "management" / "model.pkl"
)


class ManagementShapExplainer(BaseShapExplainer):
    """Produces human-readable explanations from SHAP values for the management model."""

    def _load_shap_explainer(self) -> Any:
        return get_explainer_for_model(_MODEL_PATH)

    def _shap_aspect_label(self) -> str:
        return "management capability"

    def _derive_key_insights(
        self, score: float, key_points: Optional[list[str]]
    ) -> str:
        if key_points:
            return "; ".join(key_points)
        strength = (
            "Strong" if score >= 80 else "Adequate" if score >= 60 else "Developing"
        )
        return f"{strength} management foundation identified"

    def _fallback_reasoning(self, score: float) -> str:
        strength = (
            "Strong" if score >= 80 else "Adequate" if score >= 60 else "Developing"
        )
        return (
            f"Management evaluation based on documentation quality, organisational "
            f"maturity, and administrative structure. "
            f"{strength} management foundation identified."
        )
