"""
Socio-Economic Action Item Generator
Produces RecommendationDto list for the socio-economic aspect based on extracted data.
Uses LLM when available, falls back to rule-based generation.
"""

import logging
from typing import Any, Dict, List

from app.modules.evaluation.dto import ActionItemDto, RecommendationDto
from ..llm_action_helper import (
    generate_llm_recommendations,
)

logger = logging.getLogger(__name__)


class SocioEconomicActionItemGenerator:
    """Generates socio-economic recommendations from extracted project data."""

    async def generate(
        self, data: Dict[str, Any], success_score: float, tna_text: str = ""
    ) -> List[RecommendationDto]:
        """
        Build a list of RecommendationDto for the socio-economic aspect.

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
            section_name="Socio-Economic Impact",
            section_text=data.get("socio_economic_aspect", ""),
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
        socio_economic_aspect = data.get("socio_economic_aspect", "")
        total_workers = data.get("total_workers")
        aspect_lower = socio_economic_aspect.lower()

        action_items: List[ActionItemDto] = []
        order = 1

        if not socio_economic_aspect:
            action_items.append(
                ActionItemDto(
                    description="Provide a detailed socio-economic impact assessment including quantifiable benefits",
                    display_order=order,
                )
            )
            order += 1
        elif len(socio_economic_aspect) < 300:
            action_items.append(
                ActionItemDto(
                    description="Expand on community benefits and economic multiplier effects",
                    display_order=order,
                )
            )
            order += 1
            action_items.append(
                ActionItemDto(
                    description="Include baseline data and projected improvements",
                    display_order=order,
                )
            )
            order += 1

        if "employment" not in aspect_lower and "job creation" not in aspect_lower:
            action_items.append(
                ActionItemDto(
                    description="Quantify direct and indirect job creation opportunities",
                    display_order=order,
                )
            )
            order += 1

        if "community" not in aspect_lower:
            action_items.append(
                ActionItemDto(
                    description="Detail community development and local economic benefits",
                    display_order=order,
                )
            )
            order += 1

        if "income generation" not in aspect_lower and "livelihood" not in aspect_lower:
            action_items.append(
                ActionItemDto(
                    description="Document income generation and livelihood improvement opportunities",
                    display_order=order,
                )
            )
            order += 1

        if total_workers is not None and total_workers < 5:
            action_items.append(
                ActionItemDto(
                    description="Outline plans to increase employment impact beyond current workforce size",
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
                title="Socio-Economic Impact Enhancement",
                description="Recommendations to strengthen socio-economic benefits and community impact",
                display_order=1,
                action_items=action_items,
            )
        ]
