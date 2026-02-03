"""
Base extractor class for evaluation extractors
"""

from abc import ABC, abstractmethod
from typing import Any


class BaseExtractor(ABC):
    """Base class for all extractors"""

    @abstractmethod
    def extract(self, text: str) -> Any:
        """
        Extract information from text

        Args:
            text: The text to extract from

        Returns:
            Extracted information
        """
        pass
