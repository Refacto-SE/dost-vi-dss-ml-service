"""
Environmental SHAP Explainer
Generates explanations for the environmental & health impact / gender sensitivity aspect.

Note: Because no sklearn model backs this aspect yet, SHAP is not applicable.
Explanations are derived from score thresholds and key points until a trained
model is available.
"""

import logging
from typing import Optional

from app.modules.evaluation.dto import EvaluationExplanationDto

logger = logging.getLogger(__name__)


class EnvironmentalShapExplainer:
    """
    Produces human-readable explanations for the environmental aspect evaluation.

    SHAP support will be enabled once a dedicated trained model is available.
    """

    def explain(
        self,
        success_score: float,
        fallback_key_points: Optional[list[str]] = None,
    ) -> EvaluationExplanationDto:
        """
        Build an EvaluationExplanationDto from score thresholds and key points.

        Args:
            success_score: Rule-derived success score (0–100).
            fallback_key_points: Key observations collected during scoring.

        Returns:
            EvaluationExplanationDto with reasoning and key_insights.
        """
        key_insights = self._derive_key_insights(success_score, fallback_key_points)
        reasoning = self._derive_reasoning(success_score, fallback_key_points)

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
            return (
                "Comprehensive environmental, health, and gender sensitivity measures"
            )
        if score >= 60:
            return "Adequate environmental and social considerations with room for improvement"
        return (
            "Environmental, health, and gender sensitivity aspects require development"
        )

    def _derive_reasoning(self, score: float, key_points: Optional[list[str]]) -> str:
        points_text = f" {' '.join((key_points or [])[:2])}." if key_points else ""
        if score >= 80:
            return (
                f"Excellent environmental, health, and gender sensitivity considerations.{points_text} "
                "The project demonstrates strong commitment to sustainability and inclusivity."
            )
        if score >= 60:
            return (
                f"Good environmental and social considerations with room for improvement.{points_text} "
                "Additional focus on comprehensive impact assessment and mitigation strategies "
                "would strengthen the proposal."
            )
        if score >= 40:
            return (
                f"Adequate baseline environmental and social measures.{points_text} "
                "Significant enhancements needed in environmental impact assessment, "
                "health protocols, and gender inclusivity."
            )
        return (
            "Environmental, health, and gender sensitivity aspects require substantial "
            "development. Comprehensive assessments and frameworks needed across all areas "
            "to ensure project sustainability and social responsibility."
        )
