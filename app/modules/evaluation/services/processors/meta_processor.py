"""
Meta Processor
Handles calculation of meta-evaluation metrics and summaries
"""

import logging
from typing import Dict, List
from app.modules.evaluation.constants import SCORE_THRESHOLDS
from app.modules.evaluation.dto import (
    SectionEvaluationDto,
    MetaEvaluationDto,
    AnalysisSummaryDto,
)
from app.modules.evaluation.analyzers import (
    ScoreCalculator,
    AiSummaryGenerator,
)

logger = logging.getLogger(__name__)


class MetaProcessor:
    """Processor for meta-evaluation calculations and summaries"""

    def __init__(self):
        self.score_calculator = ScoreCalculator()
        self.ai_summary_generator = AiSummaryGenerator()

    def calculate_overall_score(self, sections: List[SectionEvaluationDto]) -> float:
        """
        Calculate overall score from section evaluations

        Args:
            sections: List of section evaluations

        Returns:
            Overall success score
        """
        logger.info("Calculating overall score")
        return self.score_calculator.calculate_with_default_weights(sections)

    async def generate_ai_summary(
        self,
        sections: List[SectionEvaluationDto],
        overall_score: float,
        aspect_texts: Dict[str, str] | None = None,
    ) -> AnalysisSummaryDto:
        """
        Generate AI analysis summary

        Args:
            sections: List of section evaluations
            overall_score: Overall success score
            aspect_texts: Raw aspect texts extracted from the proposal document,
                keyed by aspect name (e.g. ``marketing_aspect``). When provided
                these are forwarded to the LLM as additional document context.

        Returns:
            AnalysisSummaryDto with AI-generated summary
        """
        logger.info("Generating AI summary")
        return await self.ai_summary_generator.generate(sections, overall_score)

    def calculate_overall_confidence(
        self, sections: List[SectionEvaluationDto]
    ) -> float:
        """
        Calculate overall confidence score from section confidence scores

        Args:
            sections: List of section evaluations

        Returns:
            Overall confidence score (0-100)
        """
        if not sections:
            logger.warning("No sections provided for confidence calculation")
            return 0.0

        total_confidence = sum(section.confidence_score for section in sections)
        confidence = round(total_confidence / len(sections), 2)
        logger.info(f"Calculated overall confidence: {confidence}")
        return confidence

    def determine_status_label(self, overall_score: float) -> str:
        """
        Determine status label based on overall score

        Args:
            overall_score: Overall success score

        Returns:
            Status label string
        """
        if overall_score >= SCORE_THRESHOLDS.highly_recommended:
            status = "Highly Recommended"
        elif overall_score >= SCORE_THRESHOLDS.recommended:
            status = "Recommended"
        elif overall_score >= SCORE_THRESHOLDS.recommended_with_conditions:
            status = "Recommended with Conditions"
        elif overall_score >= SCORE_THRESHOLDS.needs_improvement:
            status = "Needs Improvement"
        else:
            status = "Not Recommended"

        logger.info(f"Determined status label: {status}")
        return status

    def generate_recommendation_summary(
        self, overall_score: float, sections: List[SectionEvaluationDto]
    ) -> str:
        """
        Generate overall recommendation summary

        Args:
            overall_score: Overall success score
            sections: List of section evaluations

        Returns:
            Recommendation summary string
        """
        logger.info("Generating recommendation summary")

        if overall_score >= SCORE_THRESHOLDS.recommended:
            return "The project demonstrates strong potential and is recommended for approval with continued monitoring and support."
        elif overall_score >= SCORE_THRESHOLDS.recommended_with_conditions:
            return "The project shows promise but requires addressing the identified areas for improvement before final approval."
        else:
            low_scoring = [
                s
                for s in sections
                if s.success_score < SCORE_THRESHOLDS.low_scoring_section
            ]
            if low_scoring:
                areas = ", ".join([s.section_name for s in low_scoring[:3]])
                return f"The project requires significant improvements in: {areas}. Recommend substantial revisions before resubmission."
            else:
                return "The project needs comprehensive improvements across multiple areas before it can be recommended for approval."

    def create_meta_evaluation(
        self,
        overall_score: float,
        overall_confidence: float,
        status_label: str,
        recommendation_summary: str,
    ) -> MetaEvaluationDto:
        """
        Create meta evaluation DTO

        Args:
            overall_score: Overall success score
            overall_confidence: Overall confidence score
            status_label: Status label
            recommendation_summary: Recommendation summary

        Returns:
            MetaEvaluationDto
        """
        return MetaEvaluationDto(
            overall_success_rate=overall_score,
            overall_confidence=overall_confidence,
            status_label=status_label,
            recommendationSummary=recommendation_summary,
        )
