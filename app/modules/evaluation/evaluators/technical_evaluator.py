"""
MOCK Technical Evaluator
Evaluates the technical approach and feasibility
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


class TechnicalEvaluator(BaseEvaluator):
    """Evaluate technical approach section"""

    def __init__(self):
        super().__init__("550e8400-e29b-41d4-a716-446655440001", "Technical Readiness")

    def evaluate(self, data: Dict[str, Any]) -> SectionEvaluationDto:
        """
        Evaluate technical approach and feasibility

        Args:
            data: Dictionary containing:
                - technological_aspect: Description of technical approach

        Returns:
            SectionEvaluationDto with technical analysis results
        """
        technological_aspect = data.get("technological_aspect", "")

        score = 0.0
        key_points = []
        action_items_list: List[ActionItemDto] = []
        action_order = 1

        # Evaluate based on technical documentation depth
        if technological_aspect:
            aspect_length = len(technological_aspect)

            if aspect_length > 500:
                score = 88
                key_points.append("Detailed technical approach")
                key_points.append("Comprehensive technology description")
                key_points.append("Clear technical specifications")
            elif aspect_length > 200:
                score = 72
                key_points.append("Adequate technical documentation")
                key_points.append("Technical approach outlined")
                action_items_list.extend(
                    [
                        ActionItemDto(
                            description="Provide more detailed technical specifications",
                            display_order=action_order,
                        ),
                        ActionItemDto(
                            description="Include technology stack details",
                            display_order=action_order + 1,
                        ),
                    ]
                )
                action_order += 2
            elif aspect_length > 0:
                score = 55
                key_points.append("Basic technical information")
                action_items_list.extend(
                    [
                        ActionItemDto(
                            description="Develop comprehensive technical approach",
                            display_order=action_order,
                        ),
                        ActionItemDto(
                            description="Include detailed technical specifications",
                            display_order=action_order + 1,
                        ),
                        ActionItemDto(
                            description="Describe implementation methodology",
                            display_order=action_order + 2,
                        ),
                        ActionItemDto(
                            description="Address technical risks and mitigation",
                            display_order=action_order + 3,
                        ),
                    ]
                )
                action_order += 4
            else:
                score = 35
                key_points.append("Missing technical details")
                action_items_list.append(
                    ActionItemDto(
                        description="Provide complete technical approach and specifications",
                        display_order=action_order,
                    )
                )
                action_order += 1
        else:
            score = 35
            key_points.append("No technical documentation found")
            action_items_list.extend(
                [
                    ActionItemDto(
                        description="Develop and document comprehensive technical approach",
                        display_order=action_order,
                    ),
                    ActionItemDto(
                        description="Define technology stack and architecture",
                        display_order=action_order + 1,
                    ),
                    ActionItemDto(
                        description="Outline implementation plan and timeline",
                        display_order=action_order + 2,
                    ),
                ]
            )
            action_order += 3

        # Check for key technical elements (if we had more structured data)
        tech_lower = technological_aspect.lower()

        if any(word in tech_lower for word in ["methodology", "approach", "process"]):
            key_points.append("Technical methodology defined")
        else:
            if score > 50:
                action_items_list.append(
                    ActionItemDto(
                        description="Define clear technical methodology",
                        display_order=action_order,
                    )
                )
                action_order += 1

        if any(
            word in tech_lower for word in ["specification", "requirement", "feature"]
        ):
            key_points.append("Technical specifications included")
        else:
            if score > 50:
                action_items_list.append(
                    ActionItemDto(
                        description="Provide detailed technical specifications",
                        display_order=action_order,
                    )
                )
                action_order += 1

        if any(word in tech_lower for word in ["innovation", "innovative", "novel"]):
            key_points.append("Innovation elements identified")
            score = min(score + 5, 100)  # Bonus for innovation

        if any(word in tech_lower for word in ["risk", "challenge", "mitigation"]):
            key_points.append("Technical risks acknowledged")
        else:
            if score > 50:
                action_items_list.append(
                    ActionItemDto(
                        description="Identify and address technical risks",
                        display_order=action_order,
                    )
                )
                action_order += 1

        if any(word in tech_lower for word in ["scalable", "scalability", "growth"]):
            key_points.append("Scalability considerations")
            score = min(score + 3, 100)  # Bonus for scalability

        # Generate summary and reasoning
        if score >= 80:
            reasoning = "The proposal demonstrates thorough technical planning, clear specifications, and well-defined implementation approach."
            key_insights = "Strong technical approach with clear feasibility"
        elif score >= 60:
            reasoning = "The proposal includes basic technical elements but could benefit from more detailed specifications and methodology."
            key_insights = "Adequate technical approach with room for improvement"
        else:
            reasoning = "The proposal lacks comprehensive technical planning and detailed specifications necessary for successful implementation."
            key_insights = "Technical approach needs significant development"

        # Create recommendations
        recommendations = []
        if action_items_list:
            recommendations.append(
                RecommendationDto(
                    category="Technical",
                    impact_level="High Impact" if score < 60 else "Medium Impact",
                    title="Technical Approach Enhancement",
                    description="Strengthen technical documentation and implementation planning",
                    display_order=1,
                    action_items=action_items_list,
                )
            )

        # Calculate confidence score
        confidence = 80.0
        if not technological_aspect:
            confidence = 40.0
        elif len(technological_aspect) < 200:
            confidence = 60.0

        return self._create_evaluation(
            score=score,
            confidence_score=confidence,
            reasoning=reasoning,
            key_insights=key_insights,
            recommendations=recommendations,
        )
