"""
Marketing Action Item Generator
Produces RecommendationDto list for the marketing aspect based on extracted data.
Uses LLM when available, falls back to rule-based generation.
"""

import logging
from typing import Any, Dict, List

from app.modules.evaluation.dto import ActionItemDto, RecommendationDto
from ..llm_action_helper import (
    generate_llm_recommendations,
)

logger = logging.getLogger(__name__)


class MarketingActionItemGenerator:
    """Generates marketing recommendations from extracted project data."""

    async def generate(
        self, data: Dict[str, Any], success_score: float, tna_text: str = ""
    ) -> List[RecommendationDto]:
        """
        Build a list of RecommendationDto for the marketing aspect.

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
            section_name="Marketing Strategy",
            section_text=data.get("marketing_aspect", ""),
            success_score=success_score,
            data=data,
            fallback_recommendations=rule_based,
            category="Market",
            tna_text=tna_text,
        )

    def _generate_rule_based(
        self, data: Dict[str, Any], success_score: float
    ) -> List[RecommendationDto]:
        """Rule-based fallback recommendation generation."""
        marketing_aspect = data.get("marketing_aspect", "")
        marketing_lower = marketing_aspect.lower()

        action_items: List[ActionItemDto] = []
        order = 1

        if not marketing_aspect:
            action_items.extend(
                [
                    ActionItemDto(
                        description="Develop and document a comprehensive marketing strategy",
                        display_order=order,
                    ),
                    ActionItemDto(
                        description="Conduct thorough market research",
                        display_order=order + 1,
                    ),
                    ActionItemDto(
                        description="Identify target customers and estimate market size",
                        display_order=order + 2,
                    ),
                ]
            )
            order += 3
        elif len(marketing_aspect) < 500:
            action_items.append(
                ActionItemDto(
                    description="Provide a more detailed competitive analysis",
                    display_order=order,
                )
            )
            order += 1
            action_items.append(
                ActionItemDto(
                    description="Expand on customer acquisition strategies",
                    display_order=order,
                )
            )
            order += 1

        if (
            "target market" not in marketing_lower
            and "customer segment" not in marketing_lower
        ):
            action_items.append(
                ActionItemDto(
                    description="Clearly define target market segments",
                    display_order=order,
                )
            )
            order += 1

        if "competition" not in marketing_lower and "competitor" not in marketing_lower:
            action_items.append(
                ActionItemDto(
                    description="Add a competitive landscape analysis",
                    display_order=order,
                )
            )
            order += 1

        if "pricing" not in marketing_lower and "price" not in marketing_lower:
            action_items.append(
                ActionItemDto(
                    description="Include a pricing strategy",
                    display_order=order,
                )
            )
            order += 1

        if not action_items:
            return []

        return [
            RecommendationDto(
                category="Market",
                impact_level="High Impact" if success_score < 60 else "Medium Impact",
                title="Marketing Strategy Enhancement",
                description="Strengthen marketing strategy and market analysis for better market positioning",
                display_order=1,
                action_items=action_items,
            )
        ]
