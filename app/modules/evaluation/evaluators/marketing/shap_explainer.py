"""
Marketing SHAP Explainer
Generates SHAP-based explanations for the marketing aspect prediction.
"""

import logging
import pickle
from pathlib import Path
from typing import Any, Optional

import numpy as np

from app.core.config import settings
from app.modules.evaluation.evaluators.base_shap_explainer import BaseShapExplainer

logger = logging.getLogger(__name__)

_MODEL_PATH: Path = (
    settings.trained_models_dir / "aspect_models" / "marketing" / "model.pkl"
)

_explainer = None


def _load_explainer():
    global _explainer
    if _explainer is None:
        try:
            import shap

            with open(_MODEL_PATH, "rb") as f:
                model = pickle.load(f)
            # KernelExplainer is model-agnostic and works with AdaBoostClassifier.
            # A single zero-vector row is used as the background reference.
            background = np.zeros((1, 384))
            _explainer = shap.KernelExplainer(model.predict_proba, background)
            logger.info("Marketing SHAP explainer initialised (KernelExplainer)")
        except Exception as e:
            logger.warning("Could not initialise SHAP explainer: %s", e)
    return _explainer


class MarketingShapExplainer(BaseShapExplainer):
    """Produces human-readable explanations from SHAP values for the marketing model."""

    def _load_shap_explainer(self) -> Any:
        return _load_explainer()

    def _shap_aspect_label(self) -> str:
        return "marketing aspect quality"

    def _derive_key_insights(
        self, score: float, key_points: Optional[list[str]]
    ) -> str:
        if key_points:
            return "; ".join(key_points)
        if score >= 80:
            return "Strong marketing strategy with comprehensive market analysis"
        if score >= 60:
            return "Adequate marketing approach with opportunities for enhancement"
        return "Marketing strategy needs significant development"

    def _fallback_reasoning(self, score: float) -> str:
        if score >= 80:
            return (
                "The proposal demonstrates thorough market research, clear target "
                "market identification, and well-defined marketing strategies."
            )
        if score >= 60:
            return (
                "The proposal includes basic marketing elements but could benefit "
                "from more detailed analysis and strategic planning."
            )
        return (
            "The proposal lacks comprehensive marketing analysis and strategic "
            "planning necessary for market success."
        )
