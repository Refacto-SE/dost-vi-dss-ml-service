"""
Organizational SHAP Explainer
Generates SHAP-based explanations for the organizational aspect prediction.
"""

import logging
from pathlib import Path
from typing import Any, Optional


from app.core.config import settings
from app.modules.evaluation.evaluators.base_shap_explainer import BaseShapExplainer
from app.modules.evaluation.utils.shap_factory import get_explainer_for_model

logger = logging.getLogger(__name__)

_MODEL_PATH: Path = settings.trained_models_dir / "organizational_model" / "model.pkl"


class OrganizationalShapExplainer(BaseShapExplainer):
    """Produces human-readable explanations from SHAP values for the organizational model."""

    # Feature names mirror the organizational feature_schema.json order
    FEATURE_NAMES = [
        "profit_status",
        "organization_type",
        "enterprise_type",
        "years_operated",
        "total_workers",
        "ifund",
        "total_project_cost",
        "proponent_equity",
    ]

    def _load_shap_explainer(self) -> Any:
        return get_explainer_for_model(_MODEL_PATH, background_shape=(1, 8))

    def _shap_aspect_label(self) -> str:
        return "organizational readiness"

    def _top_feature_label(self, top_idx: int) -> str:
        """Return the named organizational feature instead of a numeric index."""
        if top_idx < len(self.FEATURE_NAMES):
            return f"'{self.FEATURE_NAMES[top_idx]}'"
        return f"feature #{top_idx}"

    def _derive_key_insights(
        self, score: float, key_points: Optional[list[str]]
    ) -> str:
        if key_points:
            return "; ".join(key_points)
        if score >= 80:
            return "Strong organizational capacity"
        if score >= 60:
            return "Adequate organizational capacity with some gaps"
        return "Limited organizational capacity"

    def _fallback_reasoning(self, score: float) -> str:
        if score >= 80:
            return (
                "The organization demonstrates solid structure, experience, and "
                "resources to execute the project successfully."
            )
        if score >= 60:
            return (
                "The organization has acceptable capacity but could strengthen "
                "certain areas such as experience or workforce."
            )
        return (
            "The organization needs to build stronger capacity through experience, "
            "resources, or strategic partnerships."
        )
