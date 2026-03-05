"""
Section Processor
Handles evaluation of different proposal sections
"""

import logging
from typing import Dict, Any, List

import numpy as np

from app.modules.evaluation.constants import get_bert_embedding_dim
from app.modules.evaluation.dto import SectionEvaluationDto
from app.modules.evaluation.evaluators import (
    FinancialEvaluator,
    OrganizationalEvaluator,
    TechnicalEvaluator,
    ManagementEvaluator,
    SocioEconomicEvaluator,
    EnvironmentalEvaluator,
)
from app.modules.evaluation.evaluators.marketing import MarketingPredictor

logger = logging.getLogger(__name__)


class SectionProcessor:
    """Processor for evaluating proposal sections"""

    def __init__(self):
        self.financial_evaluator = FinancialEvaluator()
        self.organizational_evaluator = OrganizationalEvaluator()
        self.technical_evaluator = TechnicalEvaluator()
        self.management_evaluator = ManagementEvaluator()
        self.socioeconomic_evaluator = SocioEconomicEvaluator()
        self.environmental_evaluator = EnvironmentalEvaluator()
        self._marketing_predictor = MarketingPredictor()

    async def evaluate_sections(
        self, extracted_details: Dict[str, Any]
    ) -> List[SectionEvaluationDto]:
        """
        Evaluate each section of the proposal using specialized evaluators

        Args:
            extracted_details: Dictionary with extracted project details

        Returns:
            List of section evaluations
        """
        logger.info("Starting section evaluations")
        sections = []

        # Define evaluators with their names
        evaluators = [
            ("Technical", self.technical_evaluator),
            ("Financial", self.financial_evaluator),
            ("Organizational", self.organizational_evaluator),
            ("Management", self.management_evaluator),
            ("Socio-economic", self.socioeconomic_evaluator),
            ("Environmental", self.environmental_evaluator),
        ]

        # Execute all evaluations
        for name, evaluator in evaluators:
            try:
                evaluation = await evaluator.evaluate(extracted_details)
                sections.append(evaluation)
                logger.info(f"{name} evaluation completed")
            except Exception as e:
                logger.error(f"{name} evaluation failed: {e}", exc_info=True)

        logger.info(f"Completed {len(sections)} section evaluations")
        return sections

    def get_marketing_probas(
        self, extracted_details: Dict[str, Any]
    ) -> np.ndarray | None:
        """
        Run the marketing predictor to obtain its class probabilities.

        These are consumed by the DecisionService when building the
        meta-feature vector for the final decision model.

        Args:
            extracted_details: Dictionary with extracted project details

        Returns:
            1-D probability array, or None on failure.
        """
        try:
            bert_dim = get_bert_embedding_dim()
            feature_vector: np.ndarray = extracted_details.get(
                "marketing_bert_embeddings",
                extracted_details.get(
                    "bert_embeddings", np.zeros(bert_dim, dtype=np.float32)
                ),
            )
            model = self._marketing_predictor.load_model()
            vec = feature_vector.reshape(1, -1)
            proba: np.ndarray = model.predict_proba(vec)[0]
            return proba
        except Exception as e:
            logger.warning("Marketing probability extraction failed: %s", e)
            return None
