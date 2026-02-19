"""
Section Processor
Handles evaluation of different proposal sections
"""

import logging
from typing import Dict, Any, List
from app.modules.evaluation.dto import SectionEvaluationDto
from app.modules.evaluation.evaluators import (
    FinancialEvaluator,
    OrganizationalEvaluator,
    TechnicalEvaluator,
    ManagementEvaluator,
    SocioEconomicEvaluator,
    EnvironmentalEvaluator,
)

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

    def evaluate_sections(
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
                evaluation = evaluator.evaluate(extracted_details)
                sections.append(evaluation)
                logger.info(f"{name} evaluation completed")
            except Exception as e:
                logger.error(f"{name} evaluation failed: {e}", exc_info=True)

        logger.info(f"Completed {len(sections)} section evaluations")
        return sections
