"""
Score Calculator
Calculates overall scores from section evaluations
"""

import logging
from typing import List, Optional, Dict
from app.modules.evaluation.dto import SectionEvaluationDto

logger = logging.getLogger(__name__)


class ScoreCalculator:
    """Calculate overall scores from section evaluations"""

    def calculate_overall_score(
        self,
        sections: List[SectionEvaluationDto],
        weights: Optional[Dict[str, float]] = None,
    ) -> float:
        """
        Calculate weighted overall success score from section scores

        Args:
            sections: List of section evaluations
            weights: Optional dictionary of section weights (defaults to equal weights)
                    Format: {"section_id": weight}

        Returns:
            Overall weighted score (0-100)
        """
        if not sections:
            logger.warning("No sections provided for score calculation")
            return 0.0

        # Default equal weights if not provided
        if weights is None:
            weights = {section.section_id: 1.0 for section in sections}

        total_weighted_score = 0.0
        total_weight = 0.0

        for section in sections:
            weight = weights.get(section.section_id, 1.0)
            total_weighted_score += section.success_score * weight
            total_weight += weight

        if total_weight == 0:
            logger.warning("Total weight is zero, cannot calculate score")
            return 0.0

        overall_score = total_weighted_score / total_weight

        logger.info(
            f"Calculated overall score: {overall_score:.2f} from {len(sections)} sections"
        )

        return round(overall_score, 2)

    def get_default_weights(self) -> dict:
        """
        Get default section weights

        Returns:
            Dictionary of default weights
        """
        return {
            "550e8400-e29b-41d4-a716-446655440001": 1.0,  # Technical Readiness
            "550e8400-e29b-41d4-a716-446655440002": 1.2,  # Financial Capacity (higher weight)
            "550e8400-e29b-41d4-a716-446655440003": 1.0,  # Organizational Readiness
            "550e8400-e29b-41d4-a716-446655440004": 1.1,  # Management Capability (higher weight)
            "550e8400-e29b-41d4-a716-446655440005": 1.0,  # Socio-Economic Impact
            "550e8400-e29b-41d4-a716-446655440006": 0.9,  # Environmental and Health Impact
        }

    def calculate_with_default_weights(
        self, sections: List[SectionEvaluationDto]
    ) -> float:
        """
        Calculate overall score using default weights

        Args:
            sections: List of section evaluations

        Returns:
            Overall weighted score (0-100)
        """
        return self.calculate_overall_score(sections, self.get_default_weights())
