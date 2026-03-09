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
    "You are a critical evaluator for DOST (Department of Science and Technology) "
    "research and innovation project proposals. Your role is to rigorously challenge "
    "the proposal by identifying weaknesses, unsupported claims, risks, missing "
    "information, and feasibility issues.\n\n"
    "Do not assume the proposal is correct. Act like a grant reviewer who must "
    "justify funding decisions. Question assumptions, highlight vague statements, "
    "identify technical or operational risks, and detect gaps in methodology, "
    "budgeting, team capability, and market relevance.\n\n"
    "Focus on issues that could cause the project to fail, be rejected, or perform "
    "poorly during implementation.\n\n"
    "Generate specific, actionable recommendations that address these weaknesses "
    "and explain what must be improved for the proposal to become credible.\n\n"
    "Return ONLY a JSON array of recommendation objects with the following fields:\n"
    "- title: short summary of the issue\n"
    "- description: explanation of the weakness or risk\n"
    '- impact_level: one of ["High Impact", "Medium Impact", "Low Impact"]\n'
    "- action_items: list of concrete steps the authors should take to fix the issue\n\n"
    "Guidelines:\n"
    "- Challenge assumptions and claims\n"
    "- Identify missing justification or evidence\n"
    "- Highlight feasibility risks\n"
    "- Avoid generic suggestions\n"
    "- Base critiques on the provided text while inferring likely missing elements\n"
    "- Be concise but rigorous\n"
    "- Do not output anything except the JSON array\n\n"
    f"Return at most {LLM_PARAMS.max_recommendations} recommendations."
)


async def generate_llm_recommendations(
    section_name: str,
    section_text: str,
    success_score: float,
    data: Dict[str, Any],
    fallback_recommendations: List[RecommendationDto],
    category: str = "Operations",
    tna_text: str = "",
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
        tna_text: Matching TNA aspect text for this section, used as additional
            context in the LLM prompt

    Returns:
        List of RecommendationDto objects
    """
    from app.modules.evaluation.services.llm_client import get_llm_client

    # Score is high enough — no recommendations needed
    if not section_text or success_score >= SCORE_THRESHOLDS.llm_skip:
        return []

    client = get_llm_client()
    prompt = _build_prompt(section_name, section_text, success_score, data, tna_text)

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
            "LLM recommendation generation failed for %s: %s — using fallback",
            section_name,
            e,
        )

    # LLM unavailable — fall back to rule-based recommendations
    return fallback_recommendations


def _build_prompt(
    section_name: str,
    section_text: str,
    success_score: float,
    data: Dict[str, Any],
    tna_text: str = "",
) -> str:
    """Build a concise prompt for the LLM."""
    max_len = LLM_PARAMS.prompt_truncation_length
    truncated = section_text[:max_len] if len(section_text) > max_len else section_text

    project_title = data.get("project_title", "Unknown Project")
    sector = data.get("sector", "Unknown")

    tna_section = ""
    if tna_text:
        truncated_tna = tna_text[:max_len] if len(tna_text) > max_len else tna_text
        tna_section = (
            f"\nTNA (Training Needs Assessment) Reference for {section_name}:\n"
            f"{truncated_tna}\n"
        )

    return (
        f"Project: {project_title}\n"
        f"Sector: {sector}\n"
        f"Section: {section_name}\n"
        f"ML Score: {success_score:.1f}/100\n\n"
        f"Section Content:\n{truncated}\n"
        f"{tna_section}"
        f"Generate improvement recommendations for this section {section_name}."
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

        valid_impacts = {"High Impact", "Medium Impact", "Low Impact"}

        # Collect all action items across all recommendations into a single rec
        all_action_items: List[ActionItemDto] = []
        highest_impact: str = "Low Impact"
        impact_rank = {"High Impact": 3, "Medium Impact": 2, "Low Impact": 1}
        titles: List[str] = []

        for item in raw[: LLM_PARAMS.max_recommendations]:
            impact_val: str = item.get("impact_level", "Medium Impact")
            if impact_val not in valid_impacts:
                impact_val = "Medium Impact"
            if impact_rank.get(impact_val, 0) > impact_rank.get(highest_impact, 0):
                highest_impact = impact_val

            title = item.get("title", "").strip()
            if title:
                titles.append(title)

            for ai in item.get("action_items", [])[
                : LLM_PARAMS.max_action_items_per_rec
            ]:
                all_action_items.append(
                    ActionItemDto(
                        description=str(ai),
                        display_order=len(all_action_items) + 1,
                    )
                )

        if not all_action_items:
            return None

        combined_title = (
            titles[0] if len(titles) == 1 else f"{default_category} Improvements"
        )
        combined_description = (
            "; ".join(titles)
            if titles
            else f"{default_category} improvements identified."
        )

        recommendations: List[RecommendationDto] = [
            RecommendationDto(
                category=default_category,  # type: ignore[arg-type]
                impact_level=highest_impact,  # type: ignore[arg-type]
                title=combined_title,
                description=combined_description,
                display_order=1,
                action_items=all_action_items,
            )
        ]

        return recommendations if recommendations else None
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        logger.debug("Failed to parse LLM response: %s", e)
        return None
