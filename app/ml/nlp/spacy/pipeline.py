"""Core NLP Pipeline orchestration for spaCy processing."""

import spacy
from typing import Optional, List, Dict, Any
import logging

from .processors import SentenceTokenizer, WordTokenizer, POSTagger
from .utils import validate_spacy_model
from .config import SPACY_MODEL

logger = logging.getLogger(__name__)


class NLPPipeline:
    """Core NLP Pipeline for spaCy text processing.

    This pipeline performs:
    - Sentence tokenization
    - Word tokenization
    - POS (Part-of-Speech) tagging
    """

    def __init__(
        self,
        model_name: str = SPACY_MODEL,
        disable_components: Optional[List[str]] = None,
    ):
        """Initialize the NLP pipeline.

        Args:
            model_name: Name of the spaCy model to use
            disable_components: List of pipeline components to disable

        Raises:
            OSError: If the spaCy model is not installed
        """
        self.model_name = model_name
        self.disable_components = disable_components or []

        logger.info(f"Initializing NLP Pipeline with model: {model_name}")

        if not validate_spacy_model(model_name):
            raise OSError(
                f"spaCy model '{model_name}' not found. "
                f"Install it using: python -m spacy download {model_name}"
            )

        self.nlp = spacy.load(model_name, disable=self.disable_components)
        logger.info(
            f"Loaded spaCy model: {self.nlp.meta['name']} v{self.nlp.meta['version']}"
        )

        self.sentence_tokenizer = SentenceTokenizer(self.nlp)
        self.word_tokenizer = WordTokenizer(self.nlp, remove_punctuation=False)
        self.pos_tagger = POSTagger(self.nlp, use_fine_grained=True)

        logger.info("NLP Pipeline initialized successfully")

    def process_text(self, text: str) -> Dict[str, Any]:
        """Process a single text through the entire pipeline.

        Args:
            text: Input text to process

        Returns:
            Dictionary containing:
                - sentences: List of sentence strings
                - word_tokens: List of word tokens
                - pos_tags: List of POS tag dictionaries
        """
        if not text or not isinstance(text, str):
            logger.warning(f"Invalid input text: {text}")
            return self._empty_result()

        try:
            sentences = self.sentence_tokenizer.process(text)
            word_tokens = self.word_tokenizer.process(text)
            pos_tags = self.pos_tagger.process(text)

            result = {
                "sentences": sentences,
                "word_tokens": word_tokens,
                "pos_tags": pos_tags,
            }

            logger.debug(
                f"Processed text: {len(sentences)} sentences, {len(word_tokens)} tokens"
            )
            return result

        except Exception as e:
            logger.error(f"Error processing text: {e}", exc_info=True)
            return self._empty_result()

    def _empty_result(self) -> Dict[str, Any]:
        """Return an empty result structure.

        Returns:
            Dictionary with empty/zero values
        """
        return {
            "sentences": [],
            "word_tokens": [],
            "pos_tags": [],
        }

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        logger.info("NLP Pipeline context closed")

    def __repr__(self) -> str:
        """String representation."""
        return f"NLPPipeline(model={self.model_name}, processors=3)"
