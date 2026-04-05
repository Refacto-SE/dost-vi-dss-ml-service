"""Main NLP Pipeline orchestrator for text processing."""

import logging
import pandas as pd
from typing import TYPE_CHECKING, Optional, List

from .spacy.config import SPACY_MODEL
from .bert.integration import BERTIntegration
from .bert.config import BERT_BATCH_SIZE
from app.core.config import settings

if TYPE_CHECKING:
    from .spacy.dataframe_processor import DataFrameProcessor
    from .spacy.pipeline import NLPPipeline as SpaCyPipeline

ENABLE_SPACY = settings.enable_spacy
ENABLE_BERT = settings.enable_bert

logger = logging.getLogger(__name__)


class NLPPipeline:
    """Orchestrates the full NLP pipeline: spaCy processing + BERT embeddings.

    This class wires together the specialized sub-components:
    - SpaCyPipeline: Sentence tokenization, word tokenization, POS tagging (optional)
    - BERTIntegration: Embedding generation and semantic chunking (optional)
    - DataFrameProcessor: Batch DataFrame processing (requires spaCy)

    Usage:
        # Full pipeline
        with NLPPipeline() as pipeline:
            result = pipeline.process_text("Some text.")
            df = pipeline.process_dataframe(df, text_columns=["col1"])

        # BERT only (no spaCy)
        with NLPPipeline(enable_spacy=False, enable_bert=True) as pipeline:
            df = pipeline.process_dataframe(df, text_columns=["col1"], include_bert_embeddings=True)
    """

    def __init__(
        self,
        model_name: str = SPACY_MODEL,
        disable_components: Optional[List[str]] = None,
        enable_spacy: bool = ENABLE_SPACY,
        enable_bert: bool = ENABLE_BERT,
        enable_chunking: bool = False,
    ):
        """Initialize the NLP pipeline.

        Args:
            model_name: spaCy model to load
            disable_components: spaCy pipeline components to disable
            enable_spacy: Whether to enable spaCy processing
            enable_bert: Whether to enable BERT embeddings
            enable_chunking: Whether to enable semantic chunking

        Raises:
            OSError: If spaCy is enabled and the model is not installed
            ValueError: If neither spaCy nor BERT is enabled
        """
        if not enable_spacy and not enable_bert:
            raise ValueError(
                "At least one of enable_spacy or enable_bert must be True."
            )

        logger.info(
            f"Initializing NLP Pipeline (spaCy={enable_spacy}, bert={enable_bert})"
        )

        # spaCy processing (optional)
        self.spacy_pipeline: Optional["SpaCyPipeline"] = None
        self.df_processor: Optional["DataFrameProcessor"] = None
        if enable_spacy:
            from .spacy.dataframe_processor import DataFrameProcessor
            from .spacy.pipeline import NLPPipeline as SpaCyPipeline

            self.spacy_pipeline = SpaCyPipeline(
                model_name=model_name,
                disable_components=disable_components,
            )
            self.df_processor = DataFrameProcessor(self.spacy_pipeline)

        # BERT integration (lazy-loaded internally)
        self.bert_integration = BERTIntegration(
            enable_embeddings=enable_bert,
            enable_chunking=enable_chunking,
        )

        logger.info("NLP Pipeline initialized successfully")

    def process_text(self, text: str) -> dict:
        """Process a single text through the spaCy pipeline.

        Args:
            text: Input text to process

        Returns:
            Dictionary with 'sentences', 'word_tokens', and 'pos_tags'

        Raises:
            RuntimeError: If spaCy is not enabled
        """
        if self.spacy_pipeline is None:
            raise RuntimeError(
                "spaCy processing is not enabled. Initialize NLPPipeline with enable_spacy=True."
            )
        return self.spacy_pipeline.process_text(text)

    def process_dataframe(
        self,
        df: pd.DataFrame,
        text_columns: List[str],
        include_bert_embeddings: bool = ENABLE_BERT,
    ) -> pd.DataFrame:
        """Process DataFrame text columns through the enabled pipeline components.

        When spaCy is enabled, runs full spaCy processing (sentences, tokens, POS tags)
        with optional BERT embeddings via DataFrameProcessor.

        When spaCy is disabled, runs BERT-only embedding generation directly.

        Note: Returns a new DataFrame

        Args:
            df: Input DataFrame
            text_columns: Column names containing text to process
            include_bert_embeddings: Whether to generate BERT embeddings

        Returns:
            New DataFrame with added NLP feature columns per text column:
                - {column}_sentences, {column}_word_tokens, {column}_pos_tags (spaCy only)
                - {column}_bert_embeddings (if include_bert_embeddings=True)

        Raises:
            ValueError: If columns are missing
        """
        missing_columns = [col for col in text_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(f"Columns not found in DataFrame: {missing_columns}")

        result = df.copy()

        if self.df_processor is not None:
            # Full spaCy path — also handles BERT embeddings internally
            bert_service = (
                self.bert_integration.embedding_service
                if include_bert_embeddings
                else None
            )
            return self.df_processor.process(
                df=result,
                text_columns=text_columns,
                include_bert_embeddings=include_bert_embeddings,
                bert_service=bert_service,
            )

        # BERT-only path — spaCy is disabled
        if include_bert_embeddings:
            return self._generate_bert_embeddings(result, text_columns)

        logger.warning(
            "process_dataframe called but both spaCy and BERT embeddings are inactive."
        )
        return result

    def _generate_bert_embeddings(
        self,
        df: pd.DataFrame,
        text_columns: List[str],
    ) -> pd.DataFrame:
        """Generate BERT embeddings for DataFrame columns (BERT-only path).

        Args:
            df: Input DataFrame
            text_columns: Column names containing text to embed

        Returns:
            DataFrame with added {column}_bert_embeddings columns
        """
        # Short-circuit on empty DataFrame
        if df.empty:
            logger.warning("Empty DataFrame provided, skipping BERT embeddings")
            for text_column in text_columns:
                base_name = text_column.replace("_aspect", "")
                embeddings_col = f"{base_name}_bert_embeddings"
                df[embeddings_col] = None
            return df

        bert_service = self.bert_integration.embedding_service

        for text_column in text_columns:
            base_name = text_column.replace("_aspect", "")
            embeddings_col = f"{base_name}_bert_embeddings"

            logger.info(f"Generating BERT embeddings for '{text_column}'")
            texts = df[text_column].fillna("").astype(str).tolist()
            embeddings = bert_service.generate_embeddings(
                texts, batch_size=BERT_BATCH_SIZE, show_progress=False
            )

            # Initialize the column with None first
            df[embeddings_col] = None

            # Map embeddings back to original DataFrame indices
            for df_idx, embedding in zip(df.index, embeddings):
                df.at[df_idx, embeddings_col] = embedding.tolist()

            embedding_dim = len(embeddings[0]) if len(embeddings) > 0 else 0
            logger.info(
                f"Completed BERT embeddings for '{text_column}' (dim={embedding_dim})"
            )

        return df

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        logger.info("NLP Pipeline context closed")
        return False

    def __repr__(self) -> str:
        """String representation."""
        model = self.spacy_pipeline.model_name if self.spacy_pipeline else "disabled"
        return (
            f"NLPPipeline("
            f"model={model}, "
            f"bert={self.bert_integration.enable_embeddings}, "
            f"chunking={self.bert_integration.enable_chunking})"
        )
