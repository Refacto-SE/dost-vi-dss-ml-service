from abc import ABC, abstractmethod
import logging
from typing import TypeVar, Generic
import re

logger = logging.getLogger(__name__)

T = TypeVar("T")


class BaseExtractor(ABC, Generic[T]):
    """Base class for all extractors"""

    @abstractmethod
    def extract(self, text: str) -> T:
        pass

    @staticmethod
    def clean_digits(word: str) -> str:
        """Extract only digits from a word"""
        return "".join(c for c in word if c.isdigit())

    @staticmethod
    def clean_currency(word: str) -> str:
        """Remove common currency symbols and commas from a word"""
        return word.replace("PHP", "").replace("php", "").replace(",", "").strip()

    @staticmethod
    def extract_amount(word: str) -> float | None:
        """Extract numeric value from a word, handling common formats"""
        # Remove common currency symbols and separators
        cleaned = re.sub(r"[,\)\(]", "", word.lower())
        cleaned = re.sub(r"php|₱|\$", "", cleaned).strip()

        # Try to match a valid number (integer or decimal)
        match = re.match(r"^(\d+\.?\d*)$", cleaned)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                pass

        return None
