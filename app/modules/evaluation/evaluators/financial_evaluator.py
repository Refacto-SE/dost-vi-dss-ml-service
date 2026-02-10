"""
Mock Financial Evaluator
Evaluates the financial aspects of a project proposal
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


class FinancialEvaluator(BaseEvaluator):
    """Evaluate financial analysis section"""

    def __init__(self):
        super().__init__("550e8400-e29b-41d4-a716-446655440002", "Financial Capacity")

    def evaluate(self, data: Dict[str, Any]) -> SectionEvaluationDto:
        """
        Evaluate financial aspects of the project

        Args:
            data: Dictionary containing:
                - total_project_cost: Total project cost
                - ifund: IFUND requested amount
                - proponent_equity: Proponent's equity contribution
                - financial_aspect: Description of financial planning

        Returns:
            SectionEvaluationDto with financial analysis results
        """
        total_cost = data.get("total_project_cost")
        ifund = data.get("ifund")
        proponent_equity = data.get("proponent_equity")
        financial_aspect = data.get("financial_aspect", "")

        score = 0.0
        key_points = []
        action_items_list: List[ActionItemDto] = []
        action_order = 1

        # Evaluate IFUND to total cost ratio
        if total_cost and ifund and total_cost > 0:
            ifund_ratio = (ifund / total_cost) * 100

            if 30 <= ifund_ratio <= 70:
                score += 35
                key_points.append(f"Optimal IFUND ratio ({ifund_ratio:.1f}%)")
            elif 20 <= ifund_ratio < 30 or 70 < ifund_ratio <= 80:
                score += 25
                key_points.append(f"Acceptable IFUND ratio ({ifund_ratio:.1f}%)")
                action_items_list.append(
                    ActionItemDto(
                        description="Consider adjusting IFUND to 30-70% of total cost",
                        display_order=action_order,
                    )
                )
                action_order += 1
            else:
                score += 10
                key_points.append(f"Suboptimal IFUND ratio ({ifund_ratio:.1f}%)")
                action_items_list.append(
                    ActionItemDto(
                        description="IFUND ratio should be between 30-70% of total cost",
                        display_order=action_order,
                    )
                )
                action_order += 1
        else:
            action_items_list.append(
                ActionItemDto(
                    description="Missing or invalid total project cost or IFUND amount",
                    display_order=action_order,
                )
            )
            action_order += 1

        # Evaluate proponent equity contribution
        if total_cost and proponent_equity and total_cost > 0:
            equity_ratio = (proponent_equity / total_cost) * 100

            if equity_ratio >= 20:
                score += 30
                key_points.append(f"Strong equity contribution ({equity_ratio:.1f}%)")
            elif equity_ratio >= 10:
                score += 20
                key_points.append(f"Adequate equity contribution ({equity_ratio:.1f}%)")
                action_items_list.append(
                    ActionItemDto(
                        description="Consider increasing equity to at least 20%",
                        display_order=action_order,
                    )
                )
                action_order += 1
            else:
                score += 10
                key_points.append(f"Low equity contribution ({equity_ratio:.1f}%)")
                action_items_list.append(
                    ActionItemDto(
                        description="Equity contribution should be at least 20%",
                        display_order=action_order,
                    )
                )
                action_order += 1
        else:
            action_items_list.append(
                ActionItemDto(
                    description="Missing or invalid proponent equity information",
                    display_order=action_order,
                )
            )
            action_order += 1

        # Evaluate financial documentation depth
        if financial_aspect:
            aspect_length = len(financial_aspect)
            if aspect_length > 500:
                score += 35
                key_points.append("Comprehensive financial documentation")
            elif aspect_length > 200:
                score += 25
                key_points.append("Adequate financial documentation")
                action_items_list.append(
                    ActionItemDto(
                        description="Expand financial analysis with more details",
                        display_order=action_order,
                    )
                )
                action_order += 1
            else:
                score += 15
                key_points.append("Basic financial documentation")
                action_items_list.append(
                    ActionItemDto(
                        description="Provide more detailed financial analysis and projections",
                        display_order=action_order,
                    )
                )
                action_order += 1
        else:
            action_items_list.append(
                ActionItemDto(
                    description="Missing financial aspect documentation",
                    display_order=action_order,
                )
            )
            action_order += 1

        # Generate reasoning and key insights
        if score >= 80:
            reasoning = "The project demonstrates solid financial planning with optimal funding ratios and comprehensive documentation."
            key_insights = "Strong financial structure with well-balanced funding"
        elif score >= 60:
            reasoning = "The project shows acceptable financial planning but could benefit from optimization in funding ratios or documentation."
            key_insights = "Adequate financial structure with room for improvement"
        else:
            reasoning = "The project requires substantial improvements in funding structure, equity contribution, or financial documentation."
            key_insights = "Financial structure needs significant improvement"

        # Create recommendations
        recommendations = []
        if action_items_list:
            recommendations.append(
                RecommendationDto(
                    category="Financial",
                    impact_level="High Impact" if score < 60 else "Medium Impact",
                    title="Financial Structure Improvements",
                    description="Improve financial planning and documentation to ensure project viability",
                    display_order=1,
                    action_items=action_items_list,
                )
            )

        # Calculate confidence score based on data availability
        confidence = 85.0
        if not total_cost or not ifund:
            confidence -= 30
        if not proponent_equity:
            confidence -= 20
        if not financial_aspect:
            confidence -= 15

        return self._create_evaluation(
            score=score,
            confidence_score=max(confidence, 0.0),
            reasoning=reasoning,
            key_insights=key_insights,
            recommendations=recommendations,
        )
