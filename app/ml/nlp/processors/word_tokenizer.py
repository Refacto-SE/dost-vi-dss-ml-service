"""Word tokenization processor using spaCy."""

from typing import List
import logging
from .base_processor import BaseProcessor

logger = logging.getLogger(__name__)


class WordTokenizer(BaseProcessor):
    """Word tokenization using spaCy's tokenizer.

    This processor splits text into individual tokens/words.
    """

    def __init__(
        self, nlp, remove_punctuation: bool = False, remove_spaces: bool = True
    ):
        """Initialize word tokenizer.

        Args:
            nlp: spaCy language model instance
            remove_punctuation: If True, exclude punctuation tokens
            remove_spaces: If True, exclude whitespace tokens
        """
        super().__init__(nlp)
        self.remove_punctuation = remove_punctuation
        self.remove_spaces = remove_spaces

    def process(self, text: str) -> List[str]:
        """Tokenize text into words/tokens.

        Args:
            text: Input text to tokenize

        Returns:
            List of token strings

        Example:
            >>> tokenizer = WordTokenizer(nlp)
            >>> tokens = tokenizer.process("Hello, world!")
            >>> print(tokens)
            ['Hello', ',', 'world', '!']
        """
        if not text or not isinstance(text, str):
            logger.warning(f"Invalid input text: {text}")
            return []

        doc = self.nlp(text)
        tokens = []

        for token in doc:
            # Skip whitespace tokens if configured
            if self.remove_spaces and token.is_space:
                continue
            # Skip punctuation tokens if configured
            if self.remove_punctuation and token.is_punct:
                continue

            tokens.append(token.text)

        logger.debug(f"Extracted {len(tokens)} tokens")
        return tokens
