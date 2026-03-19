"""
Financial SHAP Explainer
Generates SHAP-based explanations for the financial aspect prediction.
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
    settings.trained_models_dir / "aspect_models" / "financial" / "model.pkl"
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
            logger.info("Financial SHAP explainer initialised (KernelExplainer)")
        except Exception as e:
            logger.warning("Could not initialise SHAP explainer: %s", e)
    return _explainer


class FinancialShapExplainer(BaseShapExplainer):
    """Produces human-readable explanations from SHAP values for the financial model."""

    def _load_shap_explainer(self) -> Any:
        return _load_explainer()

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
