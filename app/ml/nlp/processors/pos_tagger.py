"""POS (Part-of-Speech) tagging processor using spaCy."""

from typing import List, Dict
import logging
from .base_processor import BaseProcessor

logger = logging.getLogger(__name__)


class POSTagger(BaseProcessor):
    """Part-of-Speech tagging using spaCy.

    This processor extracts POS tags for each token in the text.
    """

    def __init__(self, nlp, use_fine_grained: bool = False):
        """Initialize POS tagger.

        Args:
            nlp: spaCy language model instance
            use_fine_grained: If True, use fine-grained POS tags (tag_),
                            otherwise use coarse-grained (pos_)
        """
        super().__init__(nlp)
        self.use_fine_grained = use_fine_grained

    def process(self, text: str) -> List[Dict[str, str]]:
        """Extract POS tags from text.

        Args:
            text: Input text to analyze

        Returns:
            List of dictionaries containing token, pos, and optional tag

        Example:
            >>> tagger = POSTagger(nlp)
            >>> pos_tags = tagger.process("The cat sat on the mat.")
            >>> print(pos_tags)
            [
                {'token': 'The', 'pos': 'DET', 'tag': 'DT'},
                {'token': 'cat', 'pos': 'NOUN', 'tag': 'NN'},
                ...
            ]
        """
        if not text or not isinstance(text, str):
            logger.warning(f"Invalid input text: {text}")
            return []

        doc = self.nlp(text)
        pos_data: List[Dict[str, str]] = []

        for token in doc:
            # Skip whitespace tokens
            if token.is_space:
                continue

            token_data: Dict[str, str] = {
                "token": token.text,
                "pos": token.pos_,  # Coarse-grained POS tag
            }

            if self.use_fine_grained:
                token_data["tag"] = token.tag_  # Fine-grained POS tag

            # Add lemma for reference
            token_data["lemma"] = token.lemma_

            pos_data.append(token_data)

        logger.debug(f"Extracted POS tags for {len(pos_data)} tokens")
        return pos_data
