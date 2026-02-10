"""
Mock Environmental Evaluator
Evaluates the environmental and health impact & gender sensitivity of a project proposal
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


class EnvironmentalEvaluator(BaseEvaluator):
    """Evaluate environmental and health impact & gender sensitivity section"""

    def __init__(self):
        super().__init__(
            "550e8400-e29b-41d4-a716-446655440006",
            "Environmental and Health Impact & Gender Sensitivity",
        )

    def evaluate(self, data: Dict[str, Any]) -> SectionEvaluationDto:
        """
        Evaluate environmental and health impact & gender sensitivity aspects of the project

        Args:
            data: Dictionary containing:
                - environmental_aspect: Description of environmental impact and mitigation
                - health_aspect: Description of health and safety considerations
                - gender_aspect: Description of gender sensitivity measures

        Returns:
            SectionEvaluationDto with evaluation results
        """
        logger.info(
            "Evaluating Environmental and Health Impact & Gender Sensitivity section"
        )

        # Extract relevant data
        environmental_aspect = data.get("environmental_aspect", "")
        health_aspect = data.get("health_aspect", "")
        gender_aspect = data.get("gender_aspect", "")

        # Mock evaluation logic
        score = 0
        confidence = 85.0
        key_points = []
        recommendations = []

        # Environmental impact assessment
        if environmental_aspect and len(environmental_aspect) > 100:
            score += 25
            key_points.append("Comprehensive environmental impact assessment provided")
        elif environmental_aspect and len(environmental_aspect) > 50:
            score += 15
            key_points.append("Basic environmental impact assessment provided")
            recommendations.append(
                RecommendationDto(
                    category="Operations",
                    impact_level="Medium Impact",
                    title="Enhance Environmental Impact Assessment",
                    description="Expand environmental impact analysis to include detailed mitigation strategies and long-term sustainability measures.",
                    display_order=1,
                    action_items=[
                        ActionItemDto(
                            description="Conduct comprehensive environmental impact study",
                            display_order=1,
                        ),
                        ActionItemDto(
                            description="Develop detailed mitigation and monitoring plan",
                            display_order=2,
                        ),
                    ],
                )
            )
        else:
            key_points.append("Limited environmental impact documentation")
            recommendations.append(
                RecommendationDto(
                    category="Operations",
                    impact_level="High Impact",
                    title="Develop Environmental Impact Assessment",
                    description="Create comprehensive environmental impact assessment including ecological effects, resource usage, and mitigation strategies.",
                    display_order=1,
                    action_items=[
                        ActionItemDto(
                            description="Engage environmental consultant for impact study",
                            display_order=1,
                        ),
                        ActionItemDto(
                            description="Document all environmental risks and mitigation plans",
                            display_order=2,
                        ),
                        ActionItemDto(
                            description="Establish environmental monitoring framework",
                            display_order=3,
                        ),
                    ],
                )
            )

        # Health and safety assessment
        if health_aspect and len(health_aspect) > 100:
            score += 25
            key_points.append("Strong health and safety protocols outlined")
        elif health_aspect and len(health_aspect) > 50:
            score += 15
            key_points.append("Basic health and safety considerations addressed")
            recommendations.append(
                RecommendationDto(
                    category="Operations",
                    impact_level="Medium Impact",
                    title="Strengthen Health and Safety Protocols",
                    description="Develop comprehensive health and safety management system with regular audits and training programs.",
                    display_order=2,
                    action_items=[
                        ActionItemDto(
                            description="Create detailed health and safety manual",
                            display_order=1,
                        ),
                        ActionItemDto(
                            description="Implement regular safety training programs",
                            display_order=2,
                        ),
                    ],
                )
            )
        else:
            key_points.append("Health and safety protocols need development")
            recommendations.append(
                RecommendationDto(
                    category="Operations",
                    impact_level="High Impact",
                    title="Establish Health and Safety Framework",
                    description="Develop comprehensive health and safety management system covering all operational aspects.",
                    display_order=2,
                    action_items=[
                        ActionItemDto(
                            description="Conduct health and safety risk assessment",
                            display_order=1,
                        ),
                        ActionItemDto(
                            description="Develop health and safety policies and procedures",
                            display_order=2,
                        ),
                        ActionItemDto(
                            description="Establish emergency response protocols",
                            display_order=3,
                        ),
                    ],
                )
            )

        # Gender sensitivity assessment
        if gender_aspect and len(gender_aspect) > 100:
            score += 25
            key_points.append(
                "Comprehensive gender sensitivity and inclusivity measures"
            )
        elif gender_aspect and len(gender_aspect) > 50:
            score += 15
            key_points.append("Basic gender sensitivity considerations included")
            recommendations.append(
                RecommendationDto(
                    category="Team",
                    impact_level="Medium Impact",
                    title="Enhance Gender Inclusivity Programs",
                    description="Expand gender sensitivity measures to include comprehensive diversity and inclusion policies.",
                    display_order=3,
                    action_items=[
                        ActionItemDto(
                            description="Develop detailed gender mainstreaming strategy",
                            display_order=1,
                        ),
                        ActionItemDto(
                            description="Implement gender-responsive budgeting",
                            display_order=2,
                        ),
                    ],
                )
            )
        else:
            key_points.append("Gender sensitivity measures require attention")
            recommendations.append(
                RecommendationDto(
                    category="Team",
                    impact_level="Medium Impact",
                    title="Develop Gender Sensitivity Framework",
                    description="Create comprehensive gender sensitivity and inclusivity framework for all project activities.",
                    display_order=3,
                    action_items=[
                        ActionItemDto(
                            description="Conduct gender impact assessment",
                            display_order=1,
                        ),
                        ActionItemDto(
                            description="Develop gender-responsive policies",
                            display_order=2,
                        ),
                        ActionItemDto(
                            description="Establish gender monitoring and evaluation system",
                            display_order=3,
                        ),
                    ],
                )
            )

        # Compliance and certifications
        compliance_keywords = [
            "certification",
            "compliance",
            "ISO",
            "standard",
            "regulation",
        ]
        if any(keyword in str(data).lower() for keyword in compliance_keywords):
            score += 15
            key_points.append("Environmental compliance and certifications referenced")
        else:
            recommendations.append(
                RecommendationDto(
                    category="Operations",
                    impact_level="Low Impact",
                    title="Pursue Environmental Certifications",
                    description="Consider obtaining relevant environmental certifications (e.g., ISO 14001) to demonstrate commitment to environmental management.",
                    display_order=4,
                    action_items=[
                        ActionItemDto(
                            description="Research applicable environmental standards and certifications",
                            display_order=1,
                        ),
                        ActionItemDto(
                            description="Develop certification roadmap",
                            display_order=2,
                        ),
                    ],
                )
            )

        # Sustainability measures
        sustainability_keywords = [
            "sustainable",
            "renewable",
            "conservation",
            "recycling",
            "green",
        ]
        if any(keyword in str(data).lower() for keyword in sustainability_keywords):
            score += 10
            key_points.append("Sustainability measures integrated into project design")

        # Cap the score at 100
        score = min(score, 100)

        # Generate explanation
        reasoning = self._generate_reasoning(score, key_points)
        key_insights = (
            "; ".join(key_points)
            if key_points
            else "Limited environmental and gender sensitivity information provided"
        )

        logger.info(
            f"Environmental evaluation completed: score={score}, confidence={confidence}"
        )

        return self._create_evaluation(
            score=float(score),
            confidence_score=confidence,
            reasoning=reasoning,
            key_insights=key_insights,
            recommendations=recommendations,
        )

    def _generate_reasoning(self, score: float, key_points: List[str]) -> str:
        """Generate reasoning based on score and key points"""
        if score >= 80:
            return f"Excellent environmental, health, and gender sensitivity considerations. {' '.join(key_points[:2])}. The project demonstrates strong commitment to sustainability and inclusivity."
        elif score >= 60:
            return f"Good environmental and social considerations with room for improvement. {' '.join(key_points[:2])}. Additional focus on comprehensive impact assessment and mitigation strategies would strengthen the proposal."
        elif score >= 40:
            return f"Adequate baseline environmental and social measures. {' '.join(key_points[:2]) if key_points else 'Basic documentation provided'}. Significant enhancements needed in environmental impact assessment, health protocols, and gender inclusivity."
        else:
            return "Environmental, health, and gender sensitivity aspects require substantial development. Comprehensive assessments and frameworks needed across all areas to ensure project sustainability and social responsibility."
