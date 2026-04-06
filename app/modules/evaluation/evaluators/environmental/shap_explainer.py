"""
Environmental SHAP Explainer
Generates SHAP-based explanations for the environmental aspect prediction.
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
    settings.trained_models_dir / "aspect_models" / "environmental" / "model.pkl"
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
            logger.info("Environmental SHAP explainer initialised (KernelExplainer)")
        except Exception as e:
            logger.warning("Could not initialise SHAP explainer: %s", e)
    return _explainer


class EnvironmentalShapExplainer(BaseShapExplainer):
    """Produces human-readable explanations from SHAP values for the environmental model."""

    def _load_shap_explainer(self) -> Any:
        return _load_explainer()

    def _shap_aspect_label(self) -> str:
        return "environmental aspect quality"

    def _derive_key_insights(
        self, score: float, key_points: Optional[list[str]]
    ) -> str:
        if key_points:
            return "; ".join(key_points)
        if score >= 80:
            return (
                "Comprehensive environmental, health, and gender sensitivity measures"
            )
        if score >= 60:
            return "Adequate environmental and social considerations with room for improvement"
        return (
            "Environmental, health, and gender sensitivity aspects require development"
        )

    def _fallback_reasoning(self, score: float) -> str:
        if score >= 80:
            return (
                "Excellent environmental, health, and gender sensitivity considerations. "
                "The project demonstrates strong commitment to sustainability and inclusivity."
            )
        if score >= 60:
            return (
                "Good environmental and social considerations with room for improvement. "
                "Additional focus on comprehensive impact assessment and mitigation strategies "
                "would strengthen the proposal."
            )
        if score >= 40:
            return (
                "Adequate baseline environmental and social measures. "
                "Significant enhancements needed in environmental impact assessment, "
                "health protocols, and gender inclusivity."
            )
        return (
            "Environmental, health, and gender sensitivity aspects require substantial "
            "development. Comprehensive assessments and frameworks needed across all areas "
            "to ensure project sustainability and social responsibility."
        )

    def _top_feature_label(self, top_idx: int) -> str:
        return f"embedding feature {top_idx}"
