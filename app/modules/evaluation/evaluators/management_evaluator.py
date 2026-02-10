"""
Mock Management Evaluator
Evaluates the management and administrative aspects of a project proposal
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


class ManagementEvaluator(BaseEvaluator):
    """Evaluate management and administrative section"""

    def __init__(self):
        super().__init__(
            "550e8400-e29b-41d4-a716-446655440004", "Management Capability"
        )

    def evaluate(self, data: Dict[str, Any]) -> SectionEvaluationDto:
        """
        Evaluate management and administrative aspects of the project

        Args:
            data: Dictionary containing:
                - management_aspect: Description of management structure and plans
                - years_operated: Years of operation
                - total_workers: Total number of workers

        Returns:
            SectionEvaluationDto with management analysis results
        """
        management_aspect = data.get("management_aspect", "")
        years_operated = data.get("years_operated")
        total_workers = data.get("total_workers")

        score = 0.0
        key_points = []
        action_items_list: List[ActionItemDto] = []
        action_order = 1

        # Evaluate based on management documentation depth
        if management_aspect:
            aspect_length = len(management_aspect)

            if aspect_length > 500:
                score = 90
                key_points.append("Comprehensive management plan documented")
                key_points.append("Detailed organizational structure outlined")
                key_points.append("Clear administrative procedures defined")
            elif aspect_length > 300:
                score = 75
                key_points.append("Adequate management planning")
                key_points.append("Basic organizational structure provided")
                action_items_list.append(
                    ActionItemDto(
                        description="Expand on key management roles and responsibilities",
                        display_order=action_order,
                    )
                )
                action_order += 1
            elif aspect_length > 150:
                score = 60
                key_points.append("Limited management documentation")
                action_items_list.append(
                    ActionItemDto(
                        description="Provide detailed organizational chart and management hierarchy",
                        display_order=action_order,
                    )
                )
                action_order += 1
                action_items_list.append(
                    ActionItemDto(
                        description="Define clear roles, responsibilities, and decision-making processes",
                        display_order=action_order,
                    )
                )
                action_order += 1
            else:
                score = 40
                key_points.append("Minimal management planning evident")
                action_items_list.append(
                    ActionItemDto(
                        description="Develop comprehensive management and administrative plan",
                        display_order=action_order,
                    )
                )
                action_order += 1

            # Check for key management indicators
            if "organizational chart" in management_aspect.lower():
                score += 5
                key_points.append("Organizational chart included")

            if (
                "job description" in management_aspect.lower()
                or "roles and responsibilities" in management_aspect.lower()
            ):
                score += 5
                key_points.append("Clear role definitions present")

            if (
                "training" in management_aspect.lower()
                or "development" in management_aspect.lower()
            ):
                score += 5
                key_points.append("Employee development strategy outlined")

            if (
                "succession plan" in management_aspect.lower()
                or "continuity" in management_aspect.lower()
            ):
                score += 5
                key_points.append("Business continuity planning evident")
        else:
            score = 30
            key_points.append("No management documentation provided")
            action_items_list.append(
                ActionItemDto(
                    description="Provide detailed management and administrative plan",
                    display_order=action_order,
                )
            )
            action_order += 1

        # Evaluate years of operation
        if years_operated is not None:
            if years_operated >= 5:
                score += 5
                key_points.append(
                    f"Established organization with {years_operated} years of operation"
                )
            elif years_operated >= 2:
                score += 3
                key_points.append(
                    f"Moderate operational experience ({years_operated} years)"
                )
            else:
                key_points.append(f"New organization ({years_operated} years)")
                action_items_list.append(
                    ActionItemDto(
                        description="Demonstrate management team's relevant experience to compensate for limited operational history",
                        display_order=action_order,
                    )
                )
                action_order += 1

        # Evaluate workforce size
        if total_workers is not None:
            if total_workers >= 20:
                score += 3
                key_points.append(
                    f"Sufficient workforce size ({total_workers} workers)"
                )
            elif total_workers >= 5:
                score += 2
                key_points.append(f"Adequate workforce ({total_workers} workers)")
            else:
                key_points.append(f"Small workforce ({total_workers} workers)")
                action_items_list.append(
                    ActionItemDto(
                        description="Consider staffing plan for project scaling and sustainability",
                        display_order=action_order,
                    )
                )
                action_order += 1

        # Ensure score doesn't exceed 100
        score = min(score, 100.0)

        # Build recommendations
        recommendations = []
        if action_items_list:
            recommendations.append(
                RecommendationDto(
                    category="Operations",
                    impact_level="High Impact" if score < 60 else "Medium Impact",
                    title="Management Enhancement Recommendations",
                    description="Key areas for improving management and administrative capabilities",
                    display_order=1,
                    action_items=action_items_list,
                )
            )

        # Prepare reasoning
        reasoning = (
            f"Management evaluation based on documentation quality, organizational maturity, "
            f"and administrative structure. "
            f"{'Strong' if score >= 80 else 'Adequate' if score >= 60 else 'Developing'} management foundation identified."
        )

        key_insights = (
            " | ".join(key_points)
            if key_points
            else "Limited management information available"
        )

        confidence_score = 85.0 if management_aspect else 60.0

        return self._create_evaluation(
            score=score,
            confidence_score=confidence_score,
            reasoning=reasoning,
            key_insights=key_insights,
            recommendations=recommendations,
        )
