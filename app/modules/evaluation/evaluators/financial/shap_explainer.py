"""
Financial SHAP Explainer
Generates SHAP-based explanations for the financial aspect prediction.
"""

import logging
import pickle
from typing import Optional, cast

import numpy as np

from app.core.config import settings
from app.modules.evaluation.dto import EvaluationExplanationDto

logger = logging.getLogger(__name__)

_MODEL_PATH = settings.trained_models_dir / "aspect_models" / "financial" / "model.pkl"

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


class FinancialShapExplainer:
    """Produces human-readable explanations from SHAP values for the financial model."""

    def explain(
        self,
        feature_vector: np.ndarray,
        success_score: float,
        fallback_key_points: Optional[list[str]] = None,
    ) -> EvaluationExplanationDto:
        """
        Build an EvaluationExplanationDto using SHAP values when available,
        falling back to score-based text otherwise.

        Args:
            feature_vector: 1-D numpy array of BERT embeddings (dim=384).
            success_score: Predicted success score (0–100).
            fallback_key_points: Optional list of rule-derived key points for fallback.

        Returns:
            EvaluationExplanationDto with reasoning and key_insights.
        """
        key_insights = self._derive_key_insights(success_score, fallback_key_points)
        reasoning = self._derive_reasoning(success_score, feature_vector)

        return EvaluationExplanationDto(
            reasoning=reasoning,
            key_insights=key_insights,
        )

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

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

    def _derive_reasoning(self, score: float, feature_vector: np.ndarray) -> str:
        explainer = _load_explainer()
        if explainer is not None:
            try:
                shap_values = explainer.shap_values(feature_vector.reshape(1, -1))
                # SHAP ≥0.46 returns a 3-D ndarray (n_samples, n_features, n_classes)
                # for multiclass models; older versions return a list of 2-D arrays.
                # Normalise to a 1-D importance array (n_features,) in both cases.
                if isinstance(shap_values, list):
                    sv_list = cast(list[np.ndarray], shap_values)
                    importance = np.sum([np.abs(sv[0]) for sv in sv_list], axis=0)
                else:
                    arr = shap_values[0]  # (n_features,) or (n_features, n_classes)
                    importance = (
                        np.abs(arr).sum(axis=-1) if arr.ndim > 1 else np.abs(arr)
                    )
                top_idx = int(np.argsort(importance)[-1])
                return (
                    f"Model confidence driven by embedding feature #{top_idx}. "
                    f"Score of {score:.1f} reflects the financial aspect quality "
                    f"relative to the trained distribution."
                )
            except Exception as e:
                logger.warning("SHAP explanation failed, using fallback: %s", e)

        # Score-based fallback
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
