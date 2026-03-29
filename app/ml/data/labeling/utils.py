import re
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

import pandas as pd
from app.core.config import settings

EXCEL_DIR: Path = settings.data_root_dir / "raw" / "repayments"
OUTPUT_CSV_DIR: Path = settings.csv_dir


def normalize_column_name(column_name: str) -> str:
    """Normalize a column name for tolerant matching."""
    return "".join(ch for ch in str(column_name).lower() if ch.isalnum())


def normalize_identifier(value: Any) -> str:
    """Normalize identifier values for resilient merges."""
    if pd.isna(value):
        return ""
    normalized = " ".join(str(value).strip().lower().split())
    normalized = re.sub(r"[^a-z0-9\s]", " ", normalized)  # remove special chars
    return " ".join(normalized.split())


def best_fuzzy_match(
    target: str, choices: list[str], min_ratio: float
) -> tuple[str, float] | None:
    """Find the best fuzzy match for a target string from a list of choices.

    Returns:
        A (match, ratio) tuple, or None if no match meets the threshold.
    """
    best_choice: str | None = None
    best_ratio = 0.0
    for choice in choices:
        ratio = SequenceMatcher(None, target, choice).ratio()
        if ratio > best_ratio:
            best_ratio = ratio
            best_choice = choice
    if best_choice is None or best_ratio < min_ratio:
        return None
    return best_choice, best_ratio
