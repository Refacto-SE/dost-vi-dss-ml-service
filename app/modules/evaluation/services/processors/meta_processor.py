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
    RecommendationSummaryGenerator,
)

logger = logging.getLogger(__name__)


class MetaProcessor:
    """Processor for meta-evaluation calculations and summaries"""

    def __init__(self):
        self.score_calculator = ScoreCalculator()
        self.ai_summary_generator = AiSummaryGenerator()
        self.recommendation_summary_generator = RecommendationSummaryGenerator()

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
        Determine status label based on overall score.

        Maps to frontend select values:
            >= 75  → "Likely Successful"
            >= 60  → "Moderate Risk"
            >= 45  → "At Risk"
            <  45  → "Needs Revision"

        Args:
            overall_score: Overall success score

        Returns:
            Status label string
        """
        if overall_score >= SCORE_THRESHOLDS.likely_successful:
            status = "Likely Successful"
        elif overall_score >= SCORE_THRESHOLDS.moderate_risk:
            status = "Moderate Risk"
        elif overall_score >= SCORE_THRESHOLDS.at_risk:
            status = "At Risk"
        else:
            status = "Needs Revision"

        logger.info(f"Determined status label: {status}")
        return status

    async def generate_recommendation_summary(
        self, overall_score: float, sections: List[SectionEvaluationDto]
    ) -> str:
        """
                Generate overall recommendation summary from all section recommendations.

                Delegates to RecommendationSummaryGenerator which calls the local LLM
                first and falls back to rule-based generation if unavailable.

                Args:
                    overall_score: Overall success score
                    sections: List of section evaluations

                Returns:
        w            Recommendation summary string (3–5 sentences)
        """
        logger.info("Generating recommendation summary")
        return await self.recommendation_summary_generator.generate(
            sections, overall_score
        )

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
