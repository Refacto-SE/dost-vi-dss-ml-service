from typing import Any, Dict, List

from app.modules.evaluation.dto import ActionItemDto, RecommendationDto


def generate_fallback_recommendations(
    data: Dict[str, Any], success_label: str
) -> List[RecommendationDto]:
    """Rule-based fallback recommendation generation."""
    technological_aspect = data.get("technological_aspect", "")
    tech_lower = technological_aspect.lower()

    action_items: List[ActionItemDto] = []
    order = 1

    if not technological_aspect:
        action_items.extend(
            [
                ActionItemDto(
                    description="Develop and document a comprehensive technical approach",
                    display_order=order,
                ),
                ActionItemDto(
                    description="Define the technology stack and architecture",
                    display_order=order + 1,
                ),
                ActionItemDto(
                    description="Outline the implementation plan and timeline",
                    display_order=order + 2,
                ),
            ]
        )
        order += 3
    elif len(technological_aspect) < 500:
        action_items.append(
            ActionItemDto(
                description="Provide more detailed technical specifications",
                display_order=order,
            )
        )
        order += 1

    if not any(w in tech_lower for w in ["methodology", "approach", "process"]):
        action_items.append(
            ActionItemDto(
                description="Define a clear technical methodology",
                display_order=order,
            )
        )
        order += 1

    if not any(w in tech_lower for w in ["specification", "requirement", "feature"]):
        action_items.append(
            ActionItemDto(
                description="Provide detailed technical specifications",
                display_order=order,
            )
        )
        order += 1

    if not any(w in tech_lower for w in ["risk", "challenge", "mitigation"]):
        action_items.append(
            ActionItemDto(
                description="Identify and address technical risks and mitigation strategies",
                display_order=order,
            )
        )
        order += 1

    if not action_items:
        return []

    return [
        RecommendationDto(
            category="Technical Readiness",
            impact_level="High Impact"
            if success_label.lower() == "low"
            else "Medium Impact",
            title="Technical Approach Enhancement",
            description="Strengthen technical documentation and implementation planning",
            display_order=1,
            action_items=action_items,
        )
    ]
