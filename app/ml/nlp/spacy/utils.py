"""Utility functions for spaCy NLP Pipeline."""

from pathlib import Path
from typing import List, Dict
import pandas as pd
import logging

logger = logging.getLogger(__name__)


def load_csv(filepath: Path) -> pd.DataFrame:
    """Load CSV file into pandas DataFrame.

    Args:
        filepath: Path to the CSV file

    Returns:
        Loaded DataFrame

    Raises:
        FileNotFoundError: If the file doesn't exist
        pd.errors.EmptyDataError: If the file is empty
    """
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    logger.info(f"Loading CSV from: {filepath}")
    df = pd.read_csv(filepath)
    logger.info(f"Loaded {len(df)} rows from {filepath}")
    return df


def save_csv(df: pd.DataFrame, filepath: Path) -> None:
    """Save DataFrame to CSV file.

    Args:
        df: DataFrame to save
        filepath: Path where to save the CSV file
    """
    filepath.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(filepath, index=False)
    logger.info(f"Saved {len(df)} rows to {filepath}")


def format_tokens(tokens: List[str]) -> str:
    """Format list of tokens into a string representation.

    Args:
        tokens: List of token strings

    Returns:
        Formatted string representation
    """
    return " | ".join(tokens) if tokens else ""


def format_pos_tags(pos_data: List[Dict[str, str]]) -> str:
    """Format POS tags into a readable string.

    Args:
        pos_data: List of dictionaries with token and POS tag

    Returns:
        Formatted string representation
    """
    if not pos_data:
        return ""
    return " | ".join([f"{item['token']}:{item['pos']}" for item in pos_data])


def validate_spacy_model(model_name: str) -> bool:
    """Check if a spaCy model is installed.

    Args:
        model_name: Name of the spaCy model

    Returns:
        True if model is installed, False otherwise
    """
    import spacy

    try:
        spacy.load(model_name)
        return True
    except OSError:
        logger.warning(f"spaCy model '{model_name}' not found.")
        return False
