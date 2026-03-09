"""
Management Action Item Generator
Produces RecommendationDto list for the management aspect based on extracted data.
Uses LLM when available, falls back to rule-based generation.
"""

import logging
from typing import Any, Dict, List

from app.modules.evaluation.dto import ActionItemDto, RecommendationDto
from ..llm_action_helper import (
    generate_llm_recommendations,
)

logger = logging.getLogger(__name__)


class ManagementActionItemGenerator:
    """Generates management recommendations from extracted project data."""

    async def generate(
        self, data: Dict[str, Any], success_score: float, tna_text: str = ""
    ) -> List[RecommendationDto]:
        """
        Build a list of RecommendationDto for the management aspect.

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
            section_name="Management Capability",
            section_text=data.get("management_aspect", ""),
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
        management_aspect = data.get("management_aspect", "")
        years_operated = data.get("years_operated")
        total_workers = data.get("total_workers")

        action_items: List[ActionItemDto] = []
        order = 1

        if not management_aspect:
            action_items.append(
                ActionItemDto(
                    description="Provide a detailed management and administrative plan",
                    display_order=order,
                )
            )
            order += 1
        elif len(management_aspect) < 300:
            action_items.append(
                ActionItemDto(
                    description="Provide a detailed organisational chart and management hierarchy",
                    display_order=order,
                )
            )
            order += 1
            action_items.append(
                ActionItemDto(
                    description="Define clear roles, responsibilities, and decision-making processes",
                    display_order=order,
                )
            )
            order += 1

        if (
            management_aspect
            and "organizational chart" not in management_aspect.lower()
        ):
            action_items.append(
                ActionItemDto(
                    description="Include an organisational chart",
                    display_order=order,
                )
            )
            order += 1

        if years_operated is not None and years_operated < 2:
            action_items.append(
                ActionItemDto(
                    description="Demonstrate management team's relevant experience to compensate for limited operational history",
                    display_order=order,
                )
            )
            order += 1

        if total_workers is not None and total_workers < 5:
            action_items.append(
                ActionItemDto(
                    description="Provide a staffing plan for project scaling and sustainability",
                    display_order=order,
                )
            )
            order += 1

        if not action_items:
            return []

        return [
            RecommendationDto(
                category="Operations",
                impact_level="High Impact" if success_score < 60 else "Medium Impact",
                title="Management Enhancement Recommendations",
                description="Key areas for improving management and administrative capabilities",
                display_order=1,
                action_items=action_items,
            )
        ]
