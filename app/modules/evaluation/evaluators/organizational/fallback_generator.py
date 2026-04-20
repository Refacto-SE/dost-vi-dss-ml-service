from typing import Any, Dict, List

from app.modules.evaluation.dto import ActionItemDto, RecommendationDto


def generate_fallback_recommendations(
    data: Dict[str, Any], success_label: str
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
            category="Organizational Readiness",
            impact_level="High Impact"
            if success_label.lower() == "low"
            else "Medium Impact",
            title="Organizational Capacity Enhancement",
            description="Strengthen organizational structure and capacity for project execution",
            display_order=1,
            action_items=action_items,
        )
    ]
