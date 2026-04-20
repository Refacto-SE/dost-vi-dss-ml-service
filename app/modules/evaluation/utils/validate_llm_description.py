"""Utilities for validating and normalizing LLM recommendation descriptions."""

import re
from typing import Any, List, Tuple

_ACTION_ITEMS_HEADER_REGEX = re.compile(
    r"\b(action\s*items?|next\s*steps?|recommended\s*actions?)\s*:",
    re.IGNORECASE,
)

_ACTION_ITEM_PREFIX_REGEX = re.compile(
    r"^\s*(?:[-*•]+|\d+\s*[\).:-])\s*",
)


def _extract_inline_action_items(text: str) -> List[str]:
    """Extract action item-like entries from free-form text."""
    cleaned = text.strip()
    if not cleaned:
        return []

    # If model returned a single-line numbered list (e.g., "1) ... 2) ..."), split it.
    numbered_chunks = re.split(r"\s+(?=\d+\s*[\).:-]\s*)", cleaned)
    candidate_lines = (
        numbered_chunks if len(numbered_chunks) > 1 else cleaned.splitlines()
    )

    items: List[str] = []
    for line in candidate_lines:
        normalized = _ACTION_ITEM_PREFIX_REGEX.sub("", line).strip()
        if normalized:
            items.append(normalized)

    return items


def _split_description_and_inline_actions(description: str) -> Tuple[str, List[str]]:
    """Split recommendation description from any inline 'Action Items' block."""
    source = str(description or "").strip()
    if not source:
        return "", []

    header_match = _ACTION_ITEMS_HEADER_REGEX.search(source)
    if not header_match:
        return source, []

    main_description = source[: header_match.start()].strip()
    action_block = source[header_match.end() :].strip()
    inline_items = _extract_inline_action_items(action_block)
    return main_description, inline_items


def _normalize_action_item_text(value: Any) -> str:
    """Normalize action item payload from LLM outputs into plain text."""
    if isinstance(value, dict):
        return str(value.get("description", "")).strip()
    return str(value).strip()


def validate_llm_description(
    description: Any,
    action_items: Any,
) -> Tuple[str, List[str]]:
    """Return cleaned description and normalized action items for LLM recommendations.

    This guards against model drift where the LLM places "Action Items:" blocks
    directly inside the recommendation description instead of the `action_items`
    field.
    """
    description_text, inline_action_items = _split_description_and_inline_actions(
        str(description or "")
    )

    if isinstance(action_items, list):
        provided_action_items = action_items
    elif action_items is None:
        provided_action_items = []
    else:
        provided_action_items = [action_items]

    combined_action_texts = [
        _normalize_action_item_text(ai) for ai in provided_action_items
    ]
    combined_action_texts.extend(inline_action_items)

    # Preserve order while removing empty, placeholder, and duplicate entries.
    deduped_action_texts = list(
        dict.fromkeys(
            text
            for text in combined_action_texts
            if text and text.casefold() not in {"none", "null"}
        )
    )
    return description_text, deduped_action_texts
