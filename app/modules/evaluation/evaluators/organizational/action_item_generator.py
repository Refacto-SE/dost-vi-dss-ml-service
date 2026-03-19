"""
Organizational Action Item Generator
Produces RecommendationDto list for the organizational aspect based on extracted data.
Uses LLM when available, falls back to rule-based generation.
"""

import logging
from typing import Any, Dict, List

from app.modules.evaluation.dto import ActionItemDto, RecommendationDto
from ..llm_action_helper import (
    generate_llm_recommendations,
)

logger = logging.getLogger(__name__)


class OrganizationalActionItemGenerator:
    """Generates organizational recommendations from extracted project data."""

    async def generate(
        self, data: Dict[str, Any], success_score: float, tna_text: str = ""
    ) -> List[RecommendationDto]:
        """
        Build a list of RecommendationDto for the organizational aspect.

        Attempts LLM-based generation first, falls back to rule-based.

        Args:
            data: Extracted project data dictionary.
            success_score: Predicted success score (0–100).
            tna_text: Matching TNA aspect text for additional LLM context.

        Returns:
            List of RecommendationDto objects.
        """
        rule_based = self._generate_rule_based(data, success_score)

        # For organizational, use management_aspect text as context
        section_text = data.get("management_aspect", "")
        return await generate_llm_recommendations(
            section_name="Organizational Readiness",
            section_text=section_text,
            success_score=success_score,
            data=data,
            fallback_recommendations=rule_based,
            category="Team",
            tna_text=tna_text,
        )

    def _generate_rule_based(
        self, data: Dict[str, Any], success_score: float
    ) -> List[RecommendationDto]:
        """Rule-based fallback recommendation generation."""
        organization_type = data.get("organization_type")
        enterprise_type = data.get("enterprise_type")
        profit_status = data.get("profit_status")
        years_operated = data.get("years_operated")
        total_workers = data.get("total_workers")

        action_items: List[ActionItemDto] = []
        order = 1

        if not organization_type:
            action_items.append(
                ActionItemDto(
                    description="Specify the organization type clearly",
                    display_order=order,
                )
            )
            order += 1

        if not enterprise_type:
            action_items.append(
                ActionItemDto(
                    description="Define the enterprise type",
                    display_order=order,
                )
            )
            order += 1

        if not profit_status:
            action_items.append(
                ActionItemDto(
                    description="Clarify the profit/non-profit status",
                    display_order=order,
                )
            )
            order += 1

        if years_operated is None:
            action_items.append(
                ActionItemDto(
                    description="Provide years of operation information",
                    display_order=order,
                )
            )
            order += 1
        elif years_operated < 1:
            action_items.append(
                ActionItemDto(
                    description="Demonstrate capability through partnerships or team expertise",
                    display_order=order,
                )
            )
            order += 1
        elif years_operated < 3:
            action_items.append(
                ActionItemDto(
                    description="Build a stronger operational track record",
                    display_order=order,
                )
            )
            order += 1

        if total_workers is None:
            action_items.append(
                ActionItemDto(
                    description="Provide workforce size information",
                    display_order=order,
                )
            )
            order += 1
        elif total_workers < 5:
            action_items.append(
                ActionItemDto(
                    description="Consider workforce expansion or strategic partnerships",
                    display_order=order,
                )
            )
            order += 1

        if not action_items:
            return []

        return [
            RecommendationDto(
                category="Team",
                impact_level="High Impact" if success_score < 60 else "Medium Impact",
                title="Organizational Capacity Enhancement",
                description="Strengthen organizational structure and capacity for project execution",
                display_order=1,
                action_items=action_items,
            )
        ]
