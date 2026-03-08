"""
LLM Action Item Helper
Shared utility for generating LLM-powered recommendations via Ollama.
Falls back gracefully to rule-based generation when Ollama is unavailable.
"""

import json
import logging
from typing import Any, Dict, List, Optional

from app.modules.evaluation.constants import LLM_PARAMS, SCORE_THRESHOLDS
from app.modules.evaluation.dto import ActionItemDto, RecommendationDto

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = (
    "You are a DOST (Department of Science and Technology) project evaluator. "
    "Given a project proposal section, generate specific, actionable recommendations "
    "for improvement. Return ONLY a JSON array of objects with keys: "
    '"title", "description", "impact_level" (one of "High Impact", "Medium Impact", "Low Impact"), '
    '"category" (one of "Financial", "Technical", "Team", "Market", "Operations"), '
    'and "action_items" (array of strings). '
    f"Be concise and practical. Maximum {LLM_PARAMS.max_recommendations} recommendations."
)


async def generate_llm_recommendations(
    section_name: str,
    section_text: str,
    success_score: float,
    data: Dict[str, Any],
    fallback_recommendations: List[RecommendationDto],
    category: str = "Operations",
) -> List[RecommendationDto]:
    """
    Attempt to generate recommendations via Ollama LLM, falling back
    to the provided rule-based recommendations.

    Args:
        section_name: Name of the evaluation section
        section_text: The raw aspect text for this section
        success_score: Predicted success score (0-100)
        data: Full extracted project data
        fallback_recommendations: Rule-based recommendations to use on failure
        category: Default category for LLM-generated recs

    Returns:
        List of RecommendationDto objects
    """
    from app.modules.evaluation.services.llm_client import get_llm_client

    client = get_llm_client()

    # Don't call LLM if no text or score is very high
    if not section_text or success_score >= SCORE_THRESHOLDS.llm_skip:
        return fallback_recommendations

    prompt = _build_prompt(section_name, section_text, success_score, data)

    try:
        response = await client.generate(prompt=prompt, system_prompt=_SYSTEM_PROMPT)
        if response:
            parsed = _parse_llm_response(response, category)
            if parsed:
                logger.info(
                    "LLM generated %d recommendations for %s",
                    len(parsed),
                    section_name,
                )
                return parsed
    except Exception as e:
        logger.warning(
            "LLM recommendation generation failed for %s: %s", section_name, e
        )

    return fallback_recommendations


def _build_prompt(
    section_name: str,
    section_text: str,
    success_score: float,
    data: Dict[str, Any],
) -> str:
    """Build a concise prompt for the LLM."""
    # Truncate text to avoid overwhelming the model
    max_len = LLM_PARAMS.prompt_truncation_length
    truncated = section_text[:max_len] if len(section_text) > max_len else section_text

    project_title = data.get("project_title", "Unknown Project")
    sector = data.get("sector", "Unknown")

    return (
        f"Project: {project_title}\n"
        f"Sector: {sector}\n"
        f"Section: {section_name}\n"
        f"ML Score: {success_score:.1f}/100\n\n"
        f"Section Content:\n{truncated}\n\n"
        f"Generate improvement recommendations for this section."
    )


def _parse_llm_response(
    response: str, default_category: str
) -> Optional[List[RecommendationDto]]:
    """Parse LLM JSON response into RecommendationDto objects."""
    try:
        # Try to extract JSON from the response
        start = response.find("[")
        end = response.rfind("]") + 1
        if start == -1 or end == 0:
            return None

        raw = json.loads(response[start:end])
        if not isinstance(raw, list):
            return None

        valid_categories = {"Financial", "Technical", "Team", "Market", "Operations"}
        valid_impacts = {"High Impact", "Medium Impact", "Low Impact"}

        recommendations: List[RecommendationDto] = []
        for idx, item in enumerate(raw[: LLM_PARAMS.max_recommendations], start=1):
            action_items = [
                ActionItemDto(description=str(ai), display_order=ai_idx)
                for ai_idx, ai in enumerate(
                    item.get("action_items", [])[: LLM_PARAMS.max_action_items_per_rec],
                    start=1,
                )
            ]

            category_val: str = item.get("category", default_category)
            if category_val not in valid_categories:
                category_val = default_category

            impact_val: str = item.get("impact_level", "Medium Impact")
            if impact_val not in valid_impacts:
                impact_val = "Medium Impact"

            recommendations.append(
                RecommendationDto(
                    category=category_val,  # type: ignore[arg-type]
                    impact_level=impact_val,  # type: ignore[arg-type]
                    title=item.get("title", f"{default_category} Improvement"),
                    description=item.get("description", ""),
                    display_order=idx,
                    action_items=action_items,
                )
            )

        return recommendations if recommendations else None
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        logger.debug("Failed to parse LLM response: %s", e)
        return None
