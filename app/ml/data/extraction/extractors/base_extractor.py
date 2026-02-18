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

    @staticmethod
    def is_phone_number(text: str) -> bool:
        """Check if text looks like a phone number.

        Args:
            text: The text to check

        Returns:
            True if text matches phone number patterns, False otherwise
        """
        # Remove common separators
        cleaned = re.sub(r"[\s\-\(\)]", "", text)

        # Philippine phone number patterns
        phone_patterns = [
            r"^(?:\+?63|0)9\d{9}$",  # Mobile: +639... or 09...
            r"^(?:\+?63|0)\d{10}$",  # Landline with area code
            r"^\d{11,12}$",  # 11-12 consecutive digits (likely phone)
        ]

        return any(re.match(pattern, cleaned) for pattern in phone_patterns)
