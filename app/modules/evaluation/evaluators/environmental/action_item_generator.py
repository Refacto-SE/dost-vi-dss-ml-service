"""
Environmental Action Item Generator
Produces RecommendationDto list for the environmental & health impact /
gender sensitivity aspect based on extracted data.
Uses LLM when available, falls back to rule-based generation.
"""

import logging
from typing import Any, Dict, List

from app.modules.evaluation.dto import ActionItemDto, RecommendationDto
from ..llm_action_helper import (
    generate_llm_recommendations,
)

logger = logging.getLogger(__name__)


class EnvironmentalActionItemGenerator:
    """Generates environmental and social recommendations from extracted project data."""

    async def generate(
        self, data: Dict[str, Any], success_score: float, tna_text: str = ""
    ) -> List[RecommendationDto]:
        """
        Build a list of RecommendationDto for the environmental aspect.

        Attempts LLM-based generation first, falls back to rule-based.

        Args:
            data: Extracted project data dictionary.
            success_score: Predicted success score (0–100).
            tna_text: Matching TNA aspect text for additional LLM context.
                Environmental has no direct TNA counterpart; defaults to empty.

        Returns:
            List of RecommendationDto objects.
        """
        rule_based = self._generate_rule_based(data, success_score)

        # Combine all environmental texts for context
        env_text = " ".join(
            filter(
                None,
                [
                    data.get("environmental_aspect", ""),
                    data.get("health_aspect", ""),
                    data.get("gender_aspect", ""),
                ],
            )
        )

        return await generate_llm_recommendations(
            section_name="Environmental and Health Impact & Gender Sensitivity",
            section_text=env_text,
            success_score=success_score,
            data=data,
            fallback_recommendations=rule_based,
            category="Operations",
            tna_text=tna_text,
        )

    def _generate_rule_based(
        self, data: Dict[str, Any], success_score: float
    ) -> List[RecommendationDto]:
        """Rule-based fallback recommendation generation."""
        environmental_aspect = data.get("environmental_aspect", "")
        health_aspect = data.get("health_aspect", "")
        gender_aspect = data.get("gender_aspect", "")
        data_str = str(data).lower()

        recommendations: List[RecommendationDto] = []
        rec_order = 1

        # --- Environmental impact ---
        env_items: List[ActionItemDto] = []
        if not environmental_aspect or len(environmental_aspect) <= 50:
            env_items = [
                ActionItemDto(
                    description="Engage an environmental consultant for an impact study",
                    display_order=1,
                ),
                ActionItemDto(
                    description="Document all environmental risks and mitigation plans",
                    display_order=2,
                ),
                ActionItemDto(
                    description="Establish an environmental monitoring framework",
                    display_order=3,
                ),
            ]
            impact = "High Impact"
        elif len(environmental_aspect) <= 100:
            env_items = [
                ActionItemDto(
                    description="Conduct a comprehensive environmental impact study",
                    display_order=1,
                ),
                ActionItemDto(
                    description="Develop a detailed mitigation and monitoring plan",
                    display_order=2,
                ),
            ]
            impact = "Medium Impact"

        if env_items:
            recommendations.append(
                RecommendationDto(
                    category="Operations",
                    impact_level=impact,  # type: ignore[arg-type]
                    title="Enhance Environmental Impact Assessment"
                    if environmental_aspect
                    else "Develop Environmental Impact Assessment",
                    description="Expand environmental impact analysis to include detailed mitigation strategies and long-term sustainability measures.",
                    display_order=rec_order,
                    action_items=env_items,
                )
            )
            rec_order += 1

        # --- Health & safety ---
        health_items: List[ActionItemDto] = []
        if not health_aspect or len(health_aspect) <= 50:
            health_items = [
                ActionItemDto(
                    description="Conduct a health and safety risk assessment",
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
            ]
            h_impact = "High Impact"
        elif len(health_aspect) <= 100:
            health_items = [
                ActionItemDto(
                    description="Create a detailed health and safety manual",
                    display_order=1,
                ),
                ActionItemDto(
                    description="Implement regular safety training programmes",
                    display_order=2,
                ),
            ]
            h_impact = "Medium Impact"

        if health_items:
            recommendations.append(
                RecommendationDto(
                    category="Operations",
                    impact_level=h_impact,  # type: ignore[arg-type]
                    title="Strengthen Health and Safety Protocols"
                    if health_aspect
                    else "Establish Health and Safety Framework",
                    description="Develop a comprehensive health and safety management system covering all operational aspects.",
                    display_order=rec_order,
                    action_items=health_items,
                )
            )
            rec_order += 1

        # --- Gender sensitivity ---
        gender_items: List[ActionItemDto] = []
        if not gender_aspect or len(gender_aspect) <= 50:
            gender_items = [
                ActionItemDto(
                    description="Conduct a gender impact assessment",
                    display_order=1,
                ),
                ActionItemDto(
                    description="Develop gender-responsive policies",
                    display_order=2,
                ),
                ActionItemDto(
                    description="Establish a gender monitoring and evaluation system",
                    display_order=3,
                ),
            ]
        elif len(gender_aspect) <= 100:
            gender_items = [
                ActionItemDto(
                    description="Develop a detailed gender mainstreaming strategy",
                    display_order=1,
                ),
                ActionItemDto(
                    description="Implement gender-responsive budgeting",
                    display_order=2,
                ),
            ]

        if gender_items:
            recommendations.append(
                RecommendationDto(
                    category="Team",
                    impact_level="Medium Impact",
                    title="Enhance Gender Inclusivity Programs"
                    if gender_aspect
                    else "Develop Gender Sensitivity Framework",
                    description="Create a comprehensive gender sensitivity and inclusivity framework for all project activities.",
                    display_order=rec_order,
                    action_items=gender_items,
                )
            )
            rec_order += 1

        # --- Compliance / certifications ---
        compliance_keywords = [
            "certification",
            "compliance",
            "iso",
            "standard",
            "regulation",
        ]
        if not any(kw in data_str for kw in compliance_keywords):
            recommendations.append(
                RecommendationDto(
                    category="Operations",
                    impact_level="Low Impact",
                    title="Pursue Environmental Certifications",
                    description="Consider obtaining relevant environmental certifications (e.g., ISO 14001) to demonstrate commitment to environmental management.",
                    display_order=rec_order,
                    action_items=[
                        ActionItemDto(
                            description="Research applicable environmental standards and certifications",
                            display_order=1,
                        ),
                        ActionItemDto(
                            description="Develop a certification roadmap",
                            display_order=2,
                        ),
                    ],
                )
            )

        return recommendations
