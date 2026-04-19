"""
LLM Action Item Helper
Shared utility for generating LLM-powered recommendations via Ollama.
Falls back gracefully to rule-based generation when Ollama is unavailable.
"""

import json
import logging
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.modules.evaluation.constants import SCORE_THRESHOLDS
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
    "- action_items: list of concrete steps the authors should take to fix the issue\n\n"
    "Guidelines:\n"
    "- Challenge assumptions and claims\n"
    "- Identify missing justification or evidence\n"
    "- Highlight feasibility risks\n"
    "- Avoid generic suggestions\n"
    "- Base critiques on the provided text while inferring likely missing elements\n"
    "- Be concise but rigorous\n"
    "- Do not output anything except the JSON array\n\n"
    "Return exactly the number of recommendations specified in the prompt."
)


def get_label_config(success_label: str) -> Dict[str, Any]:
    """
    Map success_label to recommendation count and impact level.

    Args:
        success_label: The predicted success classification (Low/Medium/High)

    Returns:
        Dictionary with 'count' and 'impact_level' keys
    """
    mapping = {
        "Low": {"count": 3, "impact_level": "High Impact"},
        "Medium": {"count": 2, "impact_level": "Medium Impact"},
        "High": {"count": 1, "impact_level": "Low Impact"},
    }
    return mapping.get(success_label, {"count": 2, "impact_level": "Medium Impact"})


async def generate_llm_recommendations(
    section_name: str,
    section_text: str,
    success_label: str,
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
        success_label: Predicted success classification label (Low/Medium/High)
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
    if success_label == SCORE_THRESHOLDS.llm_skip:
        return []

    # Get count and impact level from success_label
    config = get_label_config(success_label)
    count = min(config["count"], settings.llm_max_recommendations)
    impact_level = config["impact_level"]

    client = get_llm_client()
    prompt = _build_prompt(
        section_name, section_text, success_label, data, count, tna_text
    )

    try:
        response = await client.generate(prompt=prompt, system_prompt=_SYSTEM_PROMPT)
        if response:
            parsed = _parse_llm_response(response, category, count, impact_level)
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
    success_label: str,
    data: Dict[str, Any],
    recommendation_count: int,
    tna_text: str = "",
) -> str:
    """Build a concise prompt for the LLM."""
    max_len = settings.llm_prompt_truncation_length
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
        f"Rating: {success_label}\n\n"
        f"Section Content:\n{truncated}\n"
        f"{tna_section}"
        f"Generate exactly {recommendation_count} improvement recommendations for this section {section_name}."
    )


def _parse_llm_response(
    response: str,
    default_category: str,
    count: int,
    impact_level: str,
) -> Optional[List[RecommendationDto]]:
    """
    Parse LLM JSON response into RecommendationDto objects.

    Args:
        response: Raw LLM response string
        default_category: Default category for recommendations
        count: Exact number of recommendations to extract
        impact_level: Impact level to assign to all recommendations

    Returns:
        List of RecommendationDto objects or None if parsing fails
    """
    try:
        # Try to extract JSON from the response
        start = response.find("[")
        end = response.rfind("]") + 1
        if start == -1 or end == 0:
            return None

        raw = json.loads(response[start:end])
        if not isinstance(raw, list):
            return None

        recommendations: List[RecommendationDto] = []
        for i, item in enumerate(raw[:count]):
            action_items: List[ActionItemDto] = [
                ActionItemDto(
                    description=str(ai),
                    display_order=j + 1,
                )
                for j, ai in enumerate(
                    item.get("action_items", [])[: settings.llm_max_action_items]
                )
            ]

            rec = RecommendationDto(
                category=default_category,  # type: ignore[arg-type]
                impact_level=impact_level,  # type: ignore[arg-type]
                title=item.get("title", "").strip(),
                description=item.get("description", "").strip(),
                display_order=i + 1,
                action_items=action_items,
            )
            recommendations.append(rec)

        return recommendations if recommendations else None
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        logger.debug("Failed to parse LLM response: %s", e)
        return None
