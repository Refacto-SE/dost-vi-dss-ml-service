"""Main NLP Pipeline class for text processing."""

import spacy
import pandas as pd
from typing import Optional, List, Dict, Any
import logging

from .processors import SentenceTokenizer, WordTokenizer, POSTagger
from .utils import format_tokens, format_pos_tags, validate_spacy_model
from .config import SPACY_MODEL, BATCH_SIZE
from .bert.embeddings import BERTEmbeddingService
from .bert.chunker import SemanticChunker

logger = logging.getLogger(__name__)


class NLPPipeline:
    """NLP Pipeline for processing text data using spaCy and optionally BERT.

    This pipeline performs:
    - Sentence tokenization
    - Word tokenization
    - POS (Part-of-Speech) tagging
    - BERT embeddings (optional)
    - Semantic chunking (optional)
    """

    def __init__(
        self,
        model_name: str = SPACY_MODEL,
        disable_components: Optional[List[str]] = None,
        enable_bert: bool = False,
        enable_chunking: bool = False,
    ):
        """Initialize the NLP pipeline.

        Args:
            model_name: Name of the spaCy model to use
            disable_components: List of pipeline components to disable
            enable_bert: Whether to enable BERT embeddings (requires sentence-transformers)
            enable_chunking: Whether to enable semantic chunking (requires semantic-text-splitter)

        Raises:
            OSError: If the spaCy model is not installed
        """
        self.model_name = model_name
        self.disable_components = disable_components or []
        self.enable_bert = enable_bert
        self.enable_chunking = enable_chunking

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

        # Initialize BERT (lazy loading)
        self._bert_service = None
        if enable_bert:
            logger.info("BERT embeddings enabled (will load on first use)")

        # Initialize semantic chunker (lazy loading)
        self._semantic_chunker = None
        if enable_chunking:
            logger.info("Semantic chunking enabled (will load on first use)")

        logger.info("NLP Pipeline initialized successfully")

    @property
    def bert_service(self):
        """Lazy load BERT embedding service.

        Returns:
            BERTEmbeddingService instance

        Raises:
            ImportError: If sentence-transformers is not installed
            RuntimeError: If BERT is not enabled
        """
        if not self.enable_bert:
            raise RuntimeError(
                "BERT service is not enabled. Initialize NLPPipeline with enable_bert=True"
            )

        if self._bert_service is None:
            try:
                logger.info("Loading BERT embedding service...")
                self._bert_service = BERTEmbeddingService()
            except ImportError:
                logger.error(
                    "Failed to import BERT service. "
                    "Install with: poetry add sentence-transformers torch"
                )
                raise ImportError(
                    "BERT embeddings require sentence-transformers. "
                    "Install with: poetry add sentence-transformers torch"
                )
        return self._bert_service

    @property
    def semantic_chunker(self):
        """Lazy load semantic chunker.

        Returns:
            SemanticChunker instance

        Raises:
            ImportError: If semantic-text-splitter is not installed
            RuntimeError: If chunking is not enabled
        """
        if not self.enable_chunking:
            raise RuntimeError(
                "Semantic chunking is not enabled. "
                "Initialize NLPPipeline with enable_chunking=True"
            )

        if self._semantic_chunker is None:
            try:
                logger.info("Loading semantic chunker...")
                self._semantic_chunker = SemanticChunker()
            except ImportError:
                logger.error(
                    "Failed to import semantic chunker. "
                    "Install with: poetry add semantic-text-splitter"
                )
                raise ImportError(
                    "Semantic chunking requires semantic-text-splitter. "
                    "Install with: poetry add semantic-text-splitter"
                )
        return self._semantic_chunker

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
        text_columns: List[str],
        batch_size: int = BATCH_SIZE,
        include_bert_embeddings: bool = False,
    ) -> pd.DataFrame:
        """Process DataFrame columns through the NLP pipeline.

        Args:
            df: Input DataFrame
            text_columns: List of column names containing text to process
            batch_size: Number of texts to process in each batch
            include_bert_embeddings: Whether to generate BERT embeddings (requires enable_bert=True)

        Returns:
            DataFrame with additional columns for each text column:
                - {column}_sentences: Formatted sentence strings
                - {column}_word_tokens: Formatted word tokens
                - {column}_pos_tags: Formatted POS tags
                - {column}_bert_embeddings: BERT embeddings (if include_bert_embeddings=True)
        """
        # Validate columns exist
        missing_columns = [col for col in text_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(f"Columns not found in DataFrame: {missing_columns}")

        # Check BERT requirement
        if include_bert_embeddings and not self.enable_bert:
            raise ValueError(
                "BERT embeddings requested but not enabled. "
                "Initialize NLPPipeline with enable_bert=True"
            )

        logger.info(
            f"Processing {len(df)} rows from {len(text_columns)} columns: {text_columns}"
        )
        if include_bert_embeddings:
            logger.info("BERT embeddings will be generated")

        # Process each text column
        for text_column in text_columns:
            # Extract base column name (remove '_aspect' suffix if present)
            base_name = text_column.replace("_aspect", "")

            # Initialize new columns for this text column
            sentences_col = f"{base_name}_sentences"
            tokens_col = f"{base_name}_word_tokens"
            pos_col = f"{base_name}_pos_tags"
            embeddings_col = f"{base_name}_bert_embeddings"

            df[sentences_col] = None
            df[tokens_col] = None
            df[pos_col] = None

            if include_bert_embeddings:
                df[embeddings_col] = None

            logger.info(f"Processing column '{text_column}'")

            # Process spaCy features row by row
            for idx, text in enumerate(df[text_column]):
                if pd.isna(text):
                    continue

                result = self.process_text(str(text))

                # Store results in aspect-specific columns
                df.at[idx, sentences_col] = format_tokens(result["sentences"])
                df.at[idx, tokens_col] = format_tokens(result["word_tokens"])
                df.at[idx, pos_col] = format_pos_tags(result["pos_tags"])

                if (idx + 1) % batch_size == 0:
                    logger.info(
                        f"Processed {idx + 1}/{len(df)} rows for '{text_column}'"
                    )

            logger.info(f"Completed spaCy processing for '{text_column}'")

            # Generate BERT embeddings in batches (more efficient)
            if include_bert_embeddings:
                logger.info(f"Generating BERT embeddings for '{text_column}'")

                # Prepare texts (fill NaN with empty string)
                texts = df[text_column].fillna("").astype(str).tolist()

                # Generate embeddings in batch
                embeddings = self.bert_service.generate_embeddings(
                    texts, batch_size=batch_size, show_progress=False
                )

                # Store embeddings as lists
                for idx, embedding in enumerate(embeddings):
                    df.at[idx, embeddings_col] = embedding.tolist()

                logger.info(
                    f"Completed BERT embeddings for '{text_column}' "
                    f"(dim={len(embeddings[0])})"
                )

        logger.info(
            f"Completed processing all {len(text_columns)} columns for {len(df)} rows"
        )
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
