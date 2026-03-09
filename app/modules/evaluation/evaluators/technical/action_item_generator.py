"""
Technical Action Item Generator
Produces RecommendationDto list for the technical aspect based on extracted data.
Uses LLM when available, falls back to rule-based generation.
"""

import logging
from typing import Any, Dict, List

from app.modules.evaluation.dto import ActionItemDto, RecommendationDto
from ..llm_action_helper import (
    generate_llm_recommendations,
)

logger = logging.getLogger(__name__)


class TechnicalActionItemGenerator:
    """Generates technical recommendations from extracted project data."""

    async def generate(
        self, data: Dict[str, Any], success_score: float, tna_text: str = ""
    ) -> List[RecommendationDto]:
        """
        Build a list of RecommendationDto for the technical aspect.

        Attempts LLM-based generation first, falls back to rule-based.

        Args:
            data: Extracted project data dictionary.
            success_score: Predicted success score (0–100).
            tna_text: Matching TNA aspect text for additional LLM context.

        Returns:
            List of RecommendationDto objects.
        """
        rule_based = self._generate_rule_based(data, success_score)

        return await generate_llm_recommendations(
            section_name="Technical Readiness",
            section_text=data.get("technological_aspect", ""),
            success_score=success_score,
            data=data,
            fallback_recommendations=rule_based,
            category="Technical",
            tna_text=tna_text,
        )

    def _generate_rule_based(
        self, data: Dict[str, Any], success_score: float
    ) -> List[RecommendationDto]:
        """Rule-based fallback recommendation generation."""
        technological_aspect = data.get("technological_aspect", "")
        tech_lower = technological_aspect.lower()

        action_items: List[ActionItemDto] = []
        order = 1

        if not technological_aspect:
            action_items.extend(
                [
                    ActionItemDto(
                        description="Develop and document a comprehensive technical approach",
                        display_order=order,
                    ),
                    ActionItemDto(
                        description="Define the technology stack and architecture",
                        display_order=order + 1,
                    ),
                    ActionItemDto(
                        description="Outline the implementation plan and timeline",
                        display_order=order + 2,
                    ),
                ]
            )
            order += 3
        elif len(technological_aspect) < 500:
            action_items.append(
                ActionItemDto(
                    description="Provide more detailed technical specifications",
                    display_order=order,
                )
            )
            order += 1

        if not any(w in tech_lower for w in ["methodology", "approach", "process"]):
            action_items.append(
                ActionItemDto(
                    description="Define a clear technical methodology",
                    display_order=order,
                )
            )
            order += 1

        if not any(
            w in tech_lower for w in ["specification", "requirement", "feature"]
        ):
            action_items.append(
                ActionItemDto(
                    description="Provide detailed technical specifications",
                    display_order=order,
                )
            )
            order += 1

        if not any(w in tech_lower for w in ["risk", "challenge", "mitigation"]):
            action_items.append(
                ActionItemDto(
                    description="Identify and address technical risks and mitigation strategies",
                    display_order=order,
                )
            )
            order += 1

        if not action_items:
            return []

        return [
            RecommendationDto(
                category="Technical",
                impact_level="High Impact" if success_score < 60 else "Medium Impact",
                title="Technical Approach Enhancement",
                description="Strengthen technical documentation and implementation planning",
                display_order=1,
                action_items=action_items,
            )
        ]
