"""
Environmental Evaluator
Orchestrates prediction, SHAP explanation, and action item generation
for the Environmental and Health Impact & Gender Sensitivity section.
"""

import logging
from typing import Any, Dict, Optional

from ..base_evaluator import BaseEvaluator
from . import (
    EnvironmentalPredictor,
    EnvironmentalShapExplainer,
    EnvironmentalActionItemGenerator,
)
from app.modules.evaluation.constants import SectionIds
from app.modules.evaluation.dto import ModelMetadataDto, SectionEvaluationDto
from app.ml.training.config.target_config import TargetConfig

logger = logging.getLogger(__name__)


# work in progress
class EnvironmentalEvaluator(BaseEvaluator):
    """Evaluate environmental and health impact & gender sensitivity section"""

    def __init__(self):
        super().__init__(
            SectionIds.ENVIRONMENTAL,
            "Environmental and Health Impact & Gender Sensitivity",
        )
        self._predictor = EnvironmentalPredictor()
        self._explainer = EnvironmentalShapExplainer()
        self._generator = EnvironmentalActionItemGenerator()

    async def evaluate(
        self,
        data: Dict[str, Any],
        tna_data: Optional[Dict[str, Any]] = None,
    ) -> SectionEvaluationDto:
        """
        Evaluate environmental and health impact & gender sensitivity aspects.

        Args:
            data: Extracted project data dictionary containing:
                - environmental_aspect: Description of environmental impact
                - health_aspect: Description of health and safety considerations
                - gender_aspect: Description of gender sensitivity measures
            tna_data: Optional TNA aspect texts for additional LLM context.
                Environmental has no direct TNA counterpart; this is accepted
                for interface consistency.

        Returns:
            SectionEvaluationDto with evaluation results.
        """
        logger.info(
            "Evaluating Environmental and Health Impact & Gender Sensitivity section"
        )

        # 1. Predict (rule-based — no sklearn model yet for this aspect)
        success_score, confidence_score = self._predictor.predict(data)

        # 2. Classify score into label using TargetConfig thresholds
        success_label = TargetConfig().classify_rate_of_refund(success_score).title()

        # 3. Explain
        explanation = self._explainer.explain(success_score=success_score)

        # 4. Generate action items / recommendations
        # Environmental has no direct TNA aspect; pass empty string
        recommendations = await self._generator.generate(data, success_label, "")

        logger.info(
            "Environmental evaluation completed: score=%.1f, label=%s, confidence=%.1f",
            success_score,
            success_label,
            confidence_score,
        )

        dto = SectionEvaluationDto(
            section_id=self.section_id,
            section_name=self.section_name,
            success_label=success_label,
            confidence_score=confidence_score,
            explanation=explanation,
            recommendations=recommendations,
            model_version=ModelMetadataDto(
                model_name="environmental-rule-based",
                version_tag="v1.0.0",
                storage_path="N/A",  # rule-based; no trained model file
            ),
        )
        dto._success_score = success_score
        return dto
