"""
Organizational SHAP Explainer
Generates SHAP-based explanations for the organizational aspect prediction.
"""

import logging
import pickle
from typing import Optional, cast

import numpy as np

from app.core.config import settings
from app.modules.evaluation.dto import EvaluationExplanationDto

logger = logging.getLogger(__name__)

_MODEL_PATH = settings.trained_models_dir / "organizational_model" / "model.pkl"

_explainer = None


def _load_explainer():
    global _explainer
    if _explainer is None:
        try:
            import shap

            with open(_MODEL_PATH, "rb") as f:
                model = pickle.load(f)
            # KernelExplainer is model-agnostic; works with multiclass
            # GradientBoostingClassifier where TreeExplainer only supports binary.
            # A single zero-vector row (8 organizational features) is the background.
            background = np.zeros((1, 8))
            _explainer = shap.KernelExplainer(model.predict_proba, background)
            logger.info("Organizational SHAP explainer initialised (KernelExplainer)")
        except Exception as e:
            logger.warning("Could not initialise SHAP explainer: %s", e)
    return _explainer


class OrganizationalShapExplainer:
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
            feature_vector: 1-D numpy array of organizational features.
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
            return "Strong organizational capacity"
        if score >= 60:
            return "Adequate organizational capacity with some gaps"
        return "Limited organizational capacity"

    def _derive_reasoning(self, score: float, feature_vector: np.ndarray) -> str:
        explainer = _load_explainer()
        if explainer is not None:
            try:
                shap_values = explainer.shap_values(feature_vector.reshape(1, -1))
                # SHAP ≥0.46 returns a 3-D ndarray (n_samples, n_features, n_classes)
                # for multiclass models; older versions return a list of 2-D arrays.
                # Normalise to a 2-D importance array (n_features,) in both cases.
                if isinstance(shap_values, list):
                    # List of (n_samples, n_features) arrays – one per class
                    sv_list = cast(list[np.ndarray], shap_values)
                    importance = np.sum([np.abs(sv[0]) for sv in sv_list], axis=0)
                else:
                    # ndarray: (n_samples, n_features) or (n_samples, n_features, n_classes)
                    arr = shap_values[
                        0
                    ]  # drop sample dim → (n_features,) or (n_features, n_classes)
                    importance = (
                        np.abs(arr).sum(axis=-1) if arr.ndim > 1 else np.abs(arr)
                    )
                top_idx = int(np.argsort(importance)[-1])
                top_feature = (
                    self.FEATURE_NAMES[top_idx]
                    if top_idx < len(self.FEATURE_NAMES)
                    else f"feature #{top_idx}"
                )
                return (
                    f"The most influential factor was '{top_feature}'. "
                    f"Score of {score:.1f} reflects the organizational readiness "
                    f"relative to the trained distribution."
                )
            except Exception as e:
                logger.warning("SHAP explanation failed, using fallback: %s", e)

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
