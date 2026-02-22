"""Sentence tokenization processor using spaCy."""

from typing import List
import logging
from .base_processor import BaseProcessor

logger = logging.getLogger(__name__)


class SentenceTokenizer(BaseProcessor):
    """Sentence tokenization using spaCy's sentence segmentation.

    This processor splits text into individual sentences.
    """

    def process(self, text: str) -> List[str]:
        """Tokenize text into sentences.

        Args:
            text: Input text to tokenize

        Returns:
            List of sentence strings

        Example:
            >>> tokenizer = SentenceTokenizer(nlp)
            >>> sentences = tokenizer.process("Hello world. How are you?")
            >>> print(sentences)
            ['Hello world.', 'How are you?']
        """
        if not text or not isinstance(text, str):
            logger.warning(f"Invalid input text: {text}")
            return []

        doc = self.nlp(text)
        sentences = [sent.text.strip() for sent in doc.sents]
        logger.debug(f"Extracted {len(sentences)} sentences")
        return sentences
