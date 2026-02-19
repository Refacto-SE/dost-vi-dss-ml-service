"""
MOCK Organizational Evaluator
Evaluates the organizational capacity of a project proponent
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


class OrganizationalEvaluator(BaseEvaluator):
    """Evaluate organizational capacity section"""

    def __init__(self):
        super().__init__(
            "550e8400-e29b-41d4-a716-446655440003", "Organizational Readiness"
        )

    def evaluate(self, data: Dict[str, Any]) -> SectionEvaluationDto:
        """
        Evaluate organizational capacity of the proponent

        Args:
            data: Dictionary containing:
                - organization_type: Type of organization
                - enterprise_type: Type of enterprise
                - profit_status: Profit or non-profit
                - years_operated: Years in operation
                - total_workers: Number of workers

        Returns:
            SectionEvaluationDto with organizational capacity results
        """
        organization_type = data.get("organization_type")
        enterprise_type = data.get("enterprise_type")
        profit_status = data.get("profit_status")
        years_operated = data.get("years_operated")
        total_workers = data.get("total_workers")

        score = 0.0
        key_points = []
        action_items_list: List[ActionItemDto] = []
        action_order = 1

        # Evaluate organization type (20 points)
        if organization_type:
            score += 20
            key_points.append(f"Organization type: {organization_type}")
        else:
            action_items_list.append(
                ActionItemDto(
                    description="Specify organization type clearly",
                    display_order=action_order,
                )
            )
            action_order += 1

        # Evaluate enterprise type (20 points)
        if enterprise_type:
            score += 20
            key_points.append(f"Enterprise type: {enterprise_type}")
        else:
            action_items_list.append(
                ActionItemDto(
                    description="Define enterprise type",
                    display_order=action_order,
                )
            )
            action_order += 1

        # Evaluate profit status (15 points)
        if profit_status:
            score += 15
            key_points.append(f"Status: {profit_status}")
        else:
            action_items_list.append(
                ActionItemDto(
                    description="Clarify profit status",
                    display_order=action_order,
                )
            )
            action_order += 1

        # Evaluate years operated (25 points max)
        if years_operated is not None:
            if years_operated >= 5:
                score += 25
                key_points.append(f"Extensive experience ({years_operated} years)")
            elif years_operated >= 3:
                score += 20
                key_points.append(f"Good experience ({years_operated} years)")
            elif years_operated >= 1:
                score += 15
                key_points.append(f"Some experience ({years_operated} years)")
                action_items_list.append(
                    ActionItemDto(
                        description="Build more operational track record",
                        display_order=action_order,
                    )
                )
                action_order += 1
            else:
                score += 10
                key_points.append("New organization (less than 1 year)")
                action_items_list.append(
                    ActionItemDto(
                        description="Demonstrate capability through partnerships or team expertise",
                        display_order=action_order,
                    )
                )
                action_order += 1
        else:
            action_items_list.append(
                ActionItemDto(
                    description="Provide years of operation information",
                    display_order=action_order,
                )
            )
            action_order += 1

        # Evaluate workforce size (20 points max)
        if total_workers is not None:
            if total_workers >= 50:
                score += 20
                key_points.append(f"Large workforce ({total_workers} workers)")
            elif total_workers >= 20:
                score += 18
                key_points.append(f"Medium workforce ({total_workers} workers)")
            elif total_workers >= 5:
                score += 15
                key_points.append(f"Small workforce ({total_workers} workers)")
            else:
                score += 10
                key_points.append(f"Very small workforce ({total_workers} workers)")
                action_items_list.append(
                    ActionItemDto(
                        description="Consider workforce expansion or partnerships",
                        display_order=action_order,
                    )
                )
                action_order += 1
        else:
            action_items_list.append(
                ActionItemDto(
                    description="Provide workforce size information",
                    display_order=action_order,
                )
            )
            action_order += 1

        # Generate summary and reasoning
        if score >= 80:
            reasoning = "The organization demonstrates solid structure, experience, and resources to execute the project successfully."
            key_insights = "Strong organizational capacity"
        elif score >= 60:
            reasoning = "The organization has acceptable capacity but could strengthen certain areas like experience or workforce."
            key_insights = "Adequate organizational capacity with some gaps"
        else:
            reasoning = "The organization needs to build stronger capacity through experience, resources, or strategic partnerships."
            key_insights = "Limited organizational capacity"

        # Create recommendations
        recommendations = []
        if action_items_list:
            recommendations.append(
                RecommendationDto(
                    category="Team",
                    impact_level="High Impact" if score < 60 else "Medium Impact",
                    title="Organizational Capacity Enhancement",
                    description="Strengthen organizational structure and capacity for project execution",
                    display_order=1,
                    action_items=action_items_list,
                )
            )

        # Calculate confidence score
        confidence = 85.0
        if not organization_type:
            confidence -= 15
        if not enterprise_type:
            confidence -= 15
        if years_operated is None:
            confidence -= 20
        if total_workers is None:
            confidence -= 15

        return self._create_evaluation(
            score=score,
            confidence_score=max(confidence, 0.0),
            reasoning=reasoning,
            key_insights=key_insights,
            recommendations=recommendations,
        )
