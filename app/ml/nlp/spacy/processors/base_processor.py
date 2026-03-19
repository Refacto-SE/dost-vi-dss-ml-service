"""Base processor class for spaCy NLP operations."""

from abc import ABC, abstractmethod
from typing import Any
import spacy
import logging

logger = logging.getLogger(__name__)


class BaseProcessor(ABC):
    """Abstract base class for all NLP processors.

    This class provides the foundation for specific NLP processing tasks
    such as tokenization, POS tagging, etc.
    """

    def __init__(self, nlp: spacy.language.Language):
        """Initialize the processor with a spaCy language model.

        Args:
            nlp: spaCy language model instance
        """
        self.nlp = nlp
        logger.debug(f"Initialized {self.__class__.__name__}")

    @abstractmethod
    def process(self, text: str) -> Any:
        """Process the input text.

        Args:
            text: Input text to process

        Returns:
            Processed result (type depends on specific processor)
        """
        pass

    def __repr__(self) -> str:
        """String representation of the processor."""
        model_name = self.nlp.meta.get("name", "<unknown>")
        return f"{self.__class__.__name__}(model={model_name})"
