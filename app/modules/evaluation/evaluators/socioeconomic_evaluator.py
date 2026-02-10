"""
Mock Socio-Economic Evaluator
Evaluates the socio-economic impact and benefits of a project proposal
"""

import logging
from typing import Dict, Any, List
from .base_evaluator import BaseEvaluator
from app.modules.evaluation.dto import (
    SectionEvaluationDto,
    RecommendationDto,
    ActionItemDto,
)

logger = logging.getLogger(__name__)


class SocioEconomicEvaluator(BaseEvaluator):
    """Evaluate socio-economic impact section"""

    def __init__(self):
        super().__init__(
            "550e8400-e29b-41d4-a716-446655440005", "Socio-Economic Impact"
        )

    def evaluate(self, data: Dict[str, Any]) -> SectionEvaluationDto:
        """
        Evaluate socio-economic aspects of the project

        Args:
            data: Dictionary containing:
                - socio_economic_aspect: Description of socio-economic benefits and impact
                - total_workers: Total number of workers (job creation indicator)

        Returns:
            SectionEvaluationDto with socio-economic analysis results
        """
        socio_economic_aspect = data.get("socio_economic_aspect", "")
        total_workers = data.get("total_workers")

        score = 0.0
        key_points = []
        action_items_list: List[ActionItemDto] = []
        action_order = 1

        # Evaluate based on socio-economic documentation depth
        if socio_economic_aspect:
            aspect_length = len(socio_economic_aspect)

            if aspect_length > 500:
                score = 90
                key_points.append("Comprehensive socio-economic impact analysis")
                key_points.append("Clear community benefits identified")
                key_points.append("Detailed expected outcomes documented")
            elif aspect_length > 300:
                score = 75
                key_points.append("Adequate socio-economic planning")
                key_points.append("Community benefits outlined")
                action_items_list.append(
                    ActionItemDto(
                        description="Provide quantifiable metrics for socio-economic impact measurement",
                        display_order=action_order,
                    )
                )
                action_order += 1
            elif aspect_length > 150:
                score = 60
                key_points.append("Limited socio-economic impact documentation")
                action_items_list.append(
                    ActionItemDto(
                        description="Expand on community benefits and economic multiplier effects",
                        display_order=action_order,
                    )
                )
                action_order += 1
                action_items_list.append(
                    ActionItemDto(
                        description="Include baseline data and projected improvements",
                        display_order=action_order,
                    )
                )
                action_order += 1
            else:
                score = 40
                key_points.append("Minimal socio-economic analysis provided")
                action_items_list.append(
                    ActionItemDto(
                        description="Develop comprehensive socio-economic impact assessment",
                        display_order=action_order,
                    )
                )
                action_order += 1

            # Check for key socio-economic indicators
            if (
                "employment" in socio_economic_aspect.lower()
                or "job creation" in socio_economic_aspect.lower()
            ):
                score += 5
                key_points.append("Job creation potential identified")

            if (
                "community development" in socio_economic_aspect.lower()
                or "local economy" in socio_economic_aspect.lower()
            ):
                score += 5
                key_points.append("Community development impact outlined")

            if (
                "income generation" in socio_economic_aspect.lower()
                or "livelihood" in socio_economic_aspect.lower()
            ):
                score += 5
                key_points.append("Income generation opportunities documented")

            if (
                "poverty alleviation" in socio_economic_aspect.lower()
                or "social inclusion" in socio_economic_aspect.lower()
            ):
                score += 5
                key_points.append("Social welfare objectives addressed")

            if (
                "environmental" in socio_economic_aspect.lower()
                or "sustainability" in socio_economic_aspect.lower()
            ):
                score += 5
                key_points.append("Environmental sustainability considered")

            if (
                "technology transfer" in socio_economic_aspect.lower()
                or "skills development" in socio_economic_aspect.lower()
            ):
                score += 5
                key_points.append("Knowledge and skills transfer planned")

            if (
                "gender" in socio_economic_aspect.lower()
                or "women" in socio_economic_aspect.lower()
            ):
                score += 3
                key_points.append("Gender inclusivity addressed")

            if (
                "youth" in socio_economic_aspect.lower()
                or "young people" in socio_economic_aspect.lower()
            ):
                score += 3
                key_points.append("Youth engagement considered")
        else:
            score = 30
            key_points.append("No socio-economic impact documentation provided")
            action_items_list.append(
                ActionItemDto(
                    description="Provide detailed socio-economic impact assessment including quantifiable benefits",
                    display_order=action_order,
                )
            )
            action_order += 1

        # Evaluate job creation potential
        if total_workers is not None:
            if total_workers >= 50:
                score += 5
                key_points.append(
                    f"Significant employment generation ({total_workers} workers)"
                )
            elif total_workers >= 20:
                score += 3
                key_points.append(
                    f"Moderate employment impact ({total_workers} workers)"
                )
            elif total_workers >= 5:
                score += 2
                key_points.append(
                    f"Limited employment creation ({total_workers} workers)"
                )
            else:
                key_points.append(
                    f"Minimal employment impact ({total_workers} workers)"
                )

        # Ensure score doesn't exceed 100
        score = min(score, 100.0)

        # Build recommendations
        recommendations = []
        if action_items_list:
            recommendations.append(
                RecommendationDto(
                    category="Market",
                    impact_level="High Impact" if score < 60 else "Medium Impact",
                    title="Socio-Economic Impact Enhancement",
                    description="Recommendations to strengthen socio-economic benefits and community impact",
                    display_order=1,
                    action_items=action_items_list,
                )
            )

        # Add general recommendations based on score
        if score < 70:
            general_actions = []
            general_order = 1

            if "employment" not in socio_economic_aspect.lower():
                general_actions.append(
                    ActionItemDto(
                        description="Quantify direct and indirect job creation opportunities",
                        display_order=general_order,
                    )
                )
                general_order += 1

            if "community" not in socio_economic_aspect.lower():
                general_actions.append(
                    ActionItemDto(
                        description="Detail community development and local economic benefits",
                        display_order=general_order,
                    )
                )
                general_order += 1

            if general_actions:
                recommendations.append(
                    RecommendationDto(
                        category="Market",
                        impact_level="Medium Impact",
                        title="Additional Socio-Economic Considerations",
                        description="Include these elements to strengthen the socio-economic case",
                        display_order=2,
                        action_items=general_actions,
                    )
                )

        # Prepare reasoning
        reasoning = (
            f"Socio-economic evaluation based on community impact documentation, job creation potential, "
            f"and sustainable development alignment. "
            f"{'Strong' if score >= 80 else 'Moderate' if score >= 60 else 'Limited'} socio-economic benefits demonstrated."
        )

        key_insights = (
            " | ".join(key_points)
            if key_points
            else "Limited socio-economic information available"
        )

        confidence_score = 85.0 if socio_economic_aspect else 60.0

        return self._create_evaluation(
            score=score,
            confidence_score=confidence_score,
            reasoning=reasoning,
            key_insights=key_insights,
            recommendations=recommendations,
        )
