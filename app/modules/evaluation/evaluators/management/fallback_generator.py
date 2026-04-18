from typing import Any, Dict, List

from app.modules.evaluation.dto import ActionItemDto, RecommendationDto


def generate_fallback_recommendations(
    data: Dict[str, Any], success_label: str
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

    if management_aspect and "organizational chart" not in management_aspect.lower():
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
            category="Management Capability",
            impact_level="High Impact"
            if success_label.lower() == "low"
            else "Medium Impact",
            title="Management Enhancement Recommendations",
            description="Key areas for improving management and administrative capabilities",
            display_order=1,
            action_items=action_items,
        )
    ]
