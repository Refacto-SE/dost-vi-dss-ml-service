from abc import ABC, abstractmethod
import logging
from typing import TypeVar, Generic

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
