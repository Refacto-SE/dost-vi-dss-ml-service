from typing import Any, Dict, List

from app.modules.evaluation.dto import ActionItemDto, RecommendationDto


def generate_fallback_recommendations(
    data: Dict[str, Any], success_label: str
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
            category="Socio-Economic Impact",
            impact_level="High Impact"
            if success_label.lower() == "low"
            else "Medium Impact",
            title="Socio-Economic Impact Enhancement",
            description="Recommendations to strengthen socio-economic benefits and community impact",
            display_order=1,
            action_items=action_items,
        )
    ]
