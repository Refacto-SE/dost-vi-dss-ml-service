from typing import Any, Dict, List

from app.modules.evaluation.dto import ActionItemDto, RecommendationDto


def generate_fallback_recommendations(
    data: Dict[str, Any], success_label: str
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
            category="Financial Capacity",
            impact_level="High Impact"
            if success_label.lower() == "low"
            else "Medium Impact",
            title="Financial Structure Improvements",
            description="Improve financial planning and documentation to ensure project viability",
            display_order=1,
            action_items=action_items,
        )
    ]
