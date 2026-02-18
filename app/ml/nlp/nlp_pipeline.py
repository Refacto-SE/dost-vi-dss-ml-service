"""Main NLP Pipeline class for text processing."""

import spacy
import pandas as pd
from typing import Optional, List, Dict, Any
import logging

from .processors import SentenceTokenizer, WordTokenizer, POSTagger
from .utils import format_tokens, format_pos_tags, validate_spacy_model
from .config import SPACY_MODEL, BATCH_SIZE

logger = logging.getLogger(__name__)


class NLPPipeline:
    """NLP Pipeline for processing text data using spaCy.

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

        # Validate model existence
        if not validate_spacy_model(model_name):
            raise OSError(
                f"spaCy model '{model_name}' not found. "
                f"Install it using: python -m spacy download {model_name}"
            )

        # Load spaCy model
        self.nlp = spacy.load(model_name, disable=self.disable_components)
        logger.info(
            f"Loaded spaCy model: {self.nlp.meta['name']} v{self.nlp.meta['version']}"
        )

        # Initialize processors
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
            # Sentence tokenization
            sentences = self.sentence_tokenizer.process(text)

            # Word tokenization
            word_tokens = self.word_tokenizer.process(text)

            # POS tagging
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

    def process_dataframe(
        self,
        df: pd.DataFrame,
        text_column: str,
        batch_size: int = BATCH_SIZE,
    ) -> pd.DataFrame:
        """Process a DataFrame column through the NLP pipeline.

        Args:
            df: Input DataFrame
            text_column: Name of the column containing text to process
            batch_size: Number of texts to process in each batch

        Returns:
            DataFrame with additional columns:
                - sentences: Formatted sentence strings
                - word_tokens: Formatted word tokens
                - pos_tags: Formatted POS tags
        """
        if text_column not in df.columns:
            raise ValueError(f"Column '{text_column}' not found in DataFrame")

        logger.info(f"Processing {len(df)} rows from column '{text_column}'")

        # Initialize new columns
        df["sentences"] = None
        df["word_tokens"] = None
        df["pos_tags"] = None

        # Process in batches
        for idx, text in enumerate(df[text_column]):
            if pd.isna(text):
                continue

            result = self.process_text(str(text))

            # Store results
            df.at[idx, "sentences"] = format_tokens(result["sentences"])
            df.at[idx, "word_tokens"] = format_tokens(result["word_tokens"])
            df.at[idx, "pos_tags"] = format_pos_tags(result["pos_tags"])

            if (idx + 1) % batch_size == 0:
                logger.info(f"Processed {idx + 1}/{len(df)} rows")

        logger.info(f"Completed processing {len(df)} rows")
        return df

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
