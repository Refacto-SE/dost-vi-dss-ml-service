"""
Text normalization utilities
"""

import re
from typing import Optional


def normalize_company_name(name: Optional[str]) -> str:
    """
    Normalize a company name for comparison.

    Removes punctuation, extra whitespace, and converts to lowercase.

    Args:
        name: The company name to normalize

    Returns:
        Normalized company name (lowercase, no punctuation or extra spaces)
    """
    if not name:
        return ""

    # Convert to lowercase
    normalized = name.lower().strip()

    # Remove punctuation (keep only word characters and spaces)
    normalized = re.sub(r"[^\w\s]", "", normalized)

    # Remove extra whitespace
    normalized = re.sub(r"\s+", " ", normalized).strip()

    return normalized
