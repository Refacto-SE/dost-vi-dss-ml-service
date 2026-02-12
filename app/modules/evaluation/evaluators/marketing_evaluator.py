"""
Mock Marketing Evaluator
Evaluates the marketing strategy and market analysis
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


class MarketingEvaluator(BaseEvaluator):
    """Evaluate marketing strategy section"""

    def __init__(self):
        # super().__init__("SEC-MARKETING", "Market Potential")
        pass

    def evaluate(self, data: Dict[str, Any]) -> SectionEvaluationDto:
        """
        Evaluate marketing strategy and market analysis

        Args:
            data: Dictionary containing:
                - marketing_aspect: Description of marketing strategy

        Returns:
            SectionEvaluationDto with marketing analysis results
        """
        marketing_aspect = data.get("marketing_aspect", "")

        score = 0.0
        key_points = []
        action_items_list: List[ActionItemDto] = []
        action_order = 1

        # Evaluate based on marketing documentation depth
        if marketing_aspect:
            aspect_length = len(marketing_aspect)

            if aspect_length > 500:
                score = 90
                key_points.append("Comprehensive marketing strategy")
                key_points.append("Detailed market analysis provided")
                key_points.append("Clear target market identification")
            elif aspect_length > 200:
                score = 75
                key_points.append("Adequate marketing documentation")
                key_points.append("Market analysis present but could be expanded")
                action_items_list.append(
                    ActionItemDto(
                        description="Provide more detailed competitive analysis",
                        display_order=action_order,
                    )
                )
                action_order += 1
                action_items_list.append(
                    ActionItemDto(
                        description="Expand on customer acquisition strategies",
                        display_order=action_order,
                    )
                )
                action_order += 1
            elif aspect_length > 0:
                score = 50
                key_points.append("Basic marketing information")
                action_items_list.extend(
                    [
                        ActionItemDto(
                            description="Develop comprehensive marketing strategy",
                            display_order=action_order,
                        ),
                        ActionItemDto(
                            description="Include detailed market research and analysis",
                            display_order=action_order + 1,
                        ),
                        ActionItemDto(
                            description="Define clear target market segments",
                            display_order=action_order + 2,
                        ),
                        ActionItemDto(
                            description="Outline competitive positioning",
                            display_order=action_order + 3,
                        ),
                    ]
                )
                action_order += 4
            else:
                score = 30
                key_points.append("Missing marketing strategy")
                action_items_list.append(
                    ActionItemDto(
                        description="Provide complete marketing strategy and market analysis",
                        display_order=action_order,
                    )
                )
                action_order += 1
        else:
            score = 30
            key_points.append("No marketing documentation found")
            action_items_list.extend(
                [
                    ActionItemDto(
                        description="Develop and document comprehensive marketing strategy",
                        display_order=action_order,
                    ),
                    ActionItemDto(
                        description="Conduct thorough market research",
                        display_order=action_order + 1,
                    ),
                    ActionItemDto(
                        description="Identify target customers and market size",
                        display_order=action_order + 2,
                    ),
                ]
            )
            action_order += 3

        # Check for key marketing elements (if we had more structured data)
        marketing_lower = marketing_aspect.lower()

        if "target market" in marketing_lower or "customer segment" in marketing_lower:
            key_points.append("Target market identified")
        else:
            if score > 50:
                action_items_list.append(
                    ActionItemDto(
                        description="Clearly define target market segments",
                        display_order=action_order,
                    )
                )
                action_order += 1

        if "competition" in marketing_lower or "competitor" in marketing_lower:
            key_points.append("Competitive analysis included")
        else:
            if score > 50:
                action_items_list.append(
                    ActionItemDto(
                        description="Add competitive landscape analysis",
                        display_order=action_order,
                    )
                )
                action_order += 1

        if "pricing" in marketing_lower or "price" in marketing_lower:
            key_points.append("Pricing strategy mentioned")
        else:
            if score > 50:
                action_items_list.append(
                    ActionItemDto(
                        description="Include pricing strategy",
                        display_order=action_order,
                    )
                )
                action_order += 1

        # Generate summary and reasoning
        if score >= 80:
            reasoning = "The proposal demonstrates thorough market research, clear target market identification, and well-defined marketing strategies."
            key_insights = (
                "Strong marketing strategy with comprehensive market analysis"
            )
        elif score >= 60:
            reasoning = "The proposal includes basic marketing elements but could benefit from more detailed analysis and strategic planning."
            key_insights = (
                "Adequate marketing approach with opportunities for enhancement"
            )
        else:
            reasoning = "The proposal lacks comprehensive marketing analysis and strategic planning necessary for market success."
            key_insights = "Marketing strategy needs significant development"

        # Create recommendations
        recommendations = []
        if action_items_list:
            recommendations.append(
                RecommendationDto(
                    category="Market",
                    impact_level="High Impact" if score < 60 else "Medium Impact",
                    title="Marketing Strategy Enhancement",
                    description="Strengthen marketing strategy and market analysis for better market positioning",
                    display_order=1,
                    action_items=action_items_list,
                )
            )

        # Calculate confidence score
        confidence = 80.0
        if not marketing_aspect:
            confidence = 40.0
        elif len(marketing_aspect) < 200:
            confidence = 60.0

        return self._create_evaluation(
            score=score,
            confidence_score=confidence,
            reasoning=reasoning,
            key_insights=key_insights,
            recommendations=recommendations,
        )
