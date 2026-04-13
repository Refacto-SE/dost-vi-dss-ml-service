"""
Socio-Economic Action Item Generator
Produces RecommendationDto list for the socio-economic aspect based on extracted data.
Uses LLM when available, falls back to rule-based generation.
"""

import logging
from typing import Any, Dict, List

from app.modules.evaluation.dto import RecommendationDto
from ..llm_action_helper import (
    generate_llm_recommendations,
)
from .fallback_generator import generate_fallback_recommendations

logger = logging.getLogger(__name__)


class SocioEconomicActionItemGenerator:
    """Generates socio-economic recommendations from extracted project data."""

    async def generate(
        self, data: Dict[str, Any], success_label: str, tna_text: str = ""
    ) -> List[RecommendationDto]:
        """
        Build a list of RecommendationDto for the socio-economic aspect.

        Attempts LLM-based generation first, falls back to rule-based.

        Args:
            data: Extracted project data dictionary.
            success_score: Success classification label.
            tna_text: Matching TNA aspect text for additional LLM context.

        Returns:
            List of RecommendationDto objects.
        """
        rule_based = generate_fallback_recommendations(data, success_label)

        return await generate_llm_recommendations(
            section_name="Socio-Economic Impact",
            section_text=data.get("socio_economic_aspect", ""),
            success_label=success_label,
            data=data,
            fallback_recommendations=rule_based,
            category="Operations",
            tna_text=tna_text,
        )
