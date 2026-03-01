"""
Technical Evaluator
Orchestrates prediction, SHAP explanation, and action item generation
for the Technical Readiness section.
"""

import logging
from typing import Any, Dict

import numpy as np

from .base_evaluator import BaseEvaluator
from .technical import (
    TechnicalPredictor,
    TechnicalShapExplainer,
    TechnicalActionItemGenerator,
)
from app.modules.evaluation.dto import ModelMetadataDto, SectionEvaluationDto

logger = logging.getLogger(__name__)


class TechnicalEvaluator(BaseEvaluator):
    """Evaluate technical approach section"""

    def __init__(self):
        super().__init__("550e8400-e29b-41d4-a716-446655440001", "Technical Readiness")
        self._predictor = TechnicalPredictor()
        self._explainer = TechnicalShapExplainer()
        self._generator = TechnicalActionItemGenerator()

    def evaluate(self, data: Dict[str, Any]) -> SectionEvaluationDto:
        """
        Evaluate technical approach and feasibility.

        Args:
            data: Extracted project data dictionary containing technical fields
                  and a ``bert_embeddings`` key with a numpy array (dim=384).

        Returns:
            SectionEvaluationDto with technical analysis results.
        """
        logger.info("Evaluating Technical Readiness section")

        # Use technological-specific BERT embeddings, fall back to combined
        feature_vector: np.ndarray = data.get(
            "technological_bert_embeddings",
            data.get("bert_embeddings", np.zeros(384, dtype=np.float32)),
        )

        # 1. Predict
        success_score, confidence_score = self._predictor.predict(feature_vector)

        # 2. Explain
        explanation = self._explainer.explain(
            feature_vector=feature_vector,
            success_score=success_score,
        )

        # 3. Generate action items / recommendations
        recommendations = self._generator.generate(data, success_score)

        logger.info(
            "Technical evaluation completed: score=%.1f, confidence=%.1f",
            success_score,
            confidence_score,
        )

        return SectionEvaluationDto(
            section_id=self.section_id,
            section_name=self.section_name,
            success_score=success_score,
            confidence_score=confidence_score,
            explanation=explanation,
            recommendations=recommendations,
            model_version=ModelMetadataDto(
                model_name="technical-aspect-classifier",
                version_tag="v1.0.0",
                storage_path="trained_models/aspect_models/technological/model.pkl",
            ),
        )
