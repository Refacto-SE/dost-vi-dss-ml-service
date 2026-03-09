"""
Financial Action Item Generator
Produces RecommendationDto list for the financial aspect based on extracted data.
Uses LLM when available, falls back to rule-based generation.
"""

import logging
from typing import Any, Dict, List

from app.modules.evaluation.dto import ActionItemDto, RecommendationDto
from ..llm_action_helper import (
    generate_llm_recommendations,
)

logger = logging.getLogger(__name__)


class FinancialActionItemGenerator:
    """Generates financial recommendations from extracted project data."""

    async def generate(
        self, data: Dict[str, Any], success_score: float, tna_text: str = ""
    ) -> List[RecommendationDto]:
        """
        Build a list of RecommendationDto for the financial aspect.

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
            section_name="Financial Capacity",
            section_text=data.get("financial_aspect", ""),
            success_score=success_score,
            data=data,
            fallback_recommendations=rule_based,
            category="Financial",
            tna_text=tna_text,
        )

    def _generate_rule_based(
        self, data: Dict[str, Any], success_score: float
    ) -> List[RecommendationDto]:
        """Rule-based fallback recommendation generation."""
        total_cost = data.get("total_project_cost")
        ifund = data.get("ifund")
        proponent_equity = data.get("proponent_equity")
        financial_aspect = data.get("financial_aspect", "")

        action_items: List[ActionItemDto] = []
        order = 1

        # IFUND ratio check
        if total_cost and ifund and total_cost > 0:
            ratio = (ifund / total_cost) * 100
            if not (30 <= ratio <= 70):
                action_items.append(
                    ActionItemDto(
                        description=f"Adjust IFUND ratio to 30–70 % of total cost (currently {ratio:.1f} %)",
                        display_order=order,
                    )
                )
                order += 1
        else:
            action_items.append(
                ActionItemDto(
                    description="Provide valid total project cost and IFUND amount",
                    display_order=order,
                )
            )
            order += 1

        # Equity ratio check
        if total_cost and proponent_equity and total_cost > 0:
            equity_ratio = (proponent_equity / total_cost) * 100
            if equity_ratio < 20:
                action_items.append(
                    ActionItemDto(
                        description=f"Increase equity contribution to at least 20 % (currently {equity_ratio:.1f} %)",
                        display_order=order,
                    )
                )
                order += 1
        else:
            action_items.append(
                ActionItemDto(
                    description="Provide proponent equity contribution information",
                    display_order=order,
                )
            )
            order += 1

        # Financial documentation depth
        if not financial_aspect or len(financial_aspect) < 500:
            action_items.append(
                ActionItemDto(
                    description="Expand financial analysis with detailed projections and assumptions",
                    display_order=order,
                )
            )
            order += 1

        if not action_items:
            return []

        return [
            RecommendationDto(
                category="Financial",
                impact_level="High Impact" if success_score < 60 else "Medium Impact",
                title="Financial Structure Improvements",
                description="Improve financial planning and documentation to ensure project viability",
                display_order=1,
                action_items=action_items,
            )
        ]
