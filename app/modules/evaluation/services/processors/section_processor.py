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
    MarketingEvaluator,
    TechnicalEvaluator,
)

logger = logging.getLogger(__name__)


class SectionProcessor:
    """Processor for evaluating proposal sections"""

    def __init__(self):
        self.financial_evaluator = FinancialEvaluator()
        self.organizational_evaluator = OrganizationalEvaluator()
        self.marketing_evaluator = MarketingEvaluator()
        self.technical_evaluator = TechnicalEvaluator()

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

        # Financial evaluation
        try:
            financial_eval = self.financial_evaluator.evaluate(extracted_details)
            sections.append(financial_eval)
            logger.info("Financial evaluation completed")
        except Exception as e:
            logger.error(f"Financial evaluation failed: {e}", exc_info=True)

        # Organizational evaluation
        try:
            org_eval = self.organizational_evaluator.evaluate(extracted_details)
            sections.append(org_eval)
            logger.info("Organizational evaluation completed")
        except Exception as e:
            logger.error(f"Organizational evaluation failed: {e}", exc_info=True)

        # Marketing evaluation
        try:
            marketing_eval = self.marketing_evaluator.evaluate(extracted_details)
            sections.append(marketing_eval)
            logger.info("Marketing evaluation completed")
        except Exception as e:
            logger.error(f"Marketing evaluation failed: {e}", exc_info=True)

        # Technical evaluation
        try:
            technical_eval = self.technical_evaluator.evaluate(extracted_details)
            sections.append(technical_eval)
            logger.info("Technical evaluation completed")
        except Exception as e:
            logger.error(f"Technical evaluation failed: {e}", exc_info=True)

        logger.info(f"Completed {len(sections)} section evaluations")
        return sections
