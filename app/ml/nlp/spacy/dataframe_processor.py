"""DataFrame batch processing for spaCy NLP pipeline."""

import pandas as pd
import numpy as np
from typing import List, Optional, Protocol, Union
import logging

from .pipeline import NLPPipeline
from .utils import format_tokens, format_pos_tags
from .config import BATCH_SIZE

logger = logging.getLogger(__name__)


class BERTServiceProtocol(Protocol):
    """Protocol for BERT embedding service dependency."""

    def generate_embeddings(
        self,
        texts: Union[str, List[str]],
        batch_size: int = ...,
        normalize: bool = ...,
        show_progress: bool = ...,
    ) -> np.ndarray: ...


class DataFrameProcessor:
    """Processes DataFrames through the spaCy NLP pipeline with optional BERT embeddings."""

    def __init__(self, pipeline: NLPPipeline):
        """Initialize with an NLP pipeline instance.

        Args:
            pipeline: Configured NLPPipeline instance
        """
        self.pipeline = pipeline

    def process(
        self,
        df: pd.DataFrame,
        text_columns: List[str],
        batch_size: int = BATCH_SIZE,
        include_bert_embeddings: bool = False,
        bert_service: Optional[BERTServiceProtocol] = None,
    ) -> pd.DataFrame:
        """Process DataFrame columns through NLP pipeline.

        Note: Returns a new DataFrame; the original is not modified.

        Args:
            df: Input DataFrame
            text_columns: List of column names containing text
            batch_size: Number of texts per batch
            include_bert_embeddings: Whether to generate BERT embeddings
            bert_service: BERTEmbeddingService instance (required if include_bert_embeddings=True)

        Returns:
            New DataFrame with added NLP feature columns:
                - {column}_sentences: Formatted sentence strings
                - {column}_word_tokens: Formatted word tokens
                - {column}_pos_tags: Formatted POS tags
                - {column}_bert_embeddings: BERT embeddings (if include_bert_embeddings=True)

        Raises:
            ValueError: If columns not found or BERT service not provided when needed
        """
        missing_columns = [col for col in text_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(f"Columns not found in DataFrame: {missing_columns}")

        if include_bert_embeddings and bert_service is None:
            raise ValueError(
                "BERT embeddings requested but bert_service not provided. "
                "Pass a BERTEmbeddingService instance."
            )

        result = df.copy()

        logger.info(
            f"Processing {len(result)} rows from {len(text_columns)} columns: {text_columns}"
        )
        if include_bert_embeddings:
            logger.info("BERT embeddings will be generated")

        for text_column in text_columns:
            self._process_column(
                df=result,
                text_column=text_column,
                batch_size=batch_size,
                include_bert_embeddings=include_bert_embeddings,
                bert_service=bert_service,
            )

        logger.info(
            f"Completed processing all {len(text_columns)} columns for {len(result)} rows"
        )
        return result

    def _process_column(
        self,
        df: pd.DataFrame,
        text_column: str,
        batch_size: int,
        include_bert_embeddings: bool,
        bert_service: Optional[BERTServiceProtocol],
    ) -> None:
        """Process a single text column in-place on the working copy.

        Args:
            df: Working DataFrame copy to modify in-place
            text_column: Name of column to process
            batch_size: Batch size for progress logging
            include_bert_embeddings: Whether to generate embeddings
            bert_service: BERT service instance
        """
        base_name = text_column.replace("_aspect", "")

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

        for count, (df_idx, text) in enumerate(df[text_column].items(), start=1):
            if pd.isna(text):
                continue

            result = self.pipeline.process_text(str(text))

            df.at[df_idx, sentences_col] = format_tokens(result["sentences"])  # type: ignore[index]
            df.at[df_idx, tokens_col] = format_tokens(result["word_tokens"])  # type: ignore[index]
            df.at[df_idx, pos_col] = format_pos_tags(result["pos_tags"])  # type: ignore[index]

            if count % batch_size == 0:
                logger.info(f"Processed {count}/{len(df)} rows for '{text_column}'")

        logger.info(f"Completed spaCy processing for '{text_column}'")

        if include_bert_embeddings and bert_service is not None:
            self._generate_embeddings(
                df=df,
                text_column=text_column,
                embeddings_col=embeddings_col,
                batch_size=batch_size,
                bert_service=bert_service,
            )

    def _generate_embeddings(
        self,
        df: pd.DataFrame,
        text_column: str,
        embeddings_col: str,
        batch_size: int,
        bert_service: BERTServiceProtocol,
    ) -> None:
        """Generate BERT embeddings for a column on the working copy.

        Args:
            df: Working DataFrame copy to modify in-place
            text_column: Source text column
            embeddings_col: Target embeddings column
            batch_size: Batch size for processing
            bert_service: BERT embedding service
        """
        logger.info(f"Generating BERT embeddings for '{text_column}'")

        texts = df[text_column].fillna("").astype(str).tolist()

        embeddings = bert_service.generate_embeddings(
            texts, batch_size=batch_size, show_progress=False
        )

        for df_idx, embedding in zip(df.index, embeddings):
            df.at[df_idx, embeddings_col] = embedding.tolist()  # type: ignore[index]

        logger.info(
            f"Completed BERT embeddings for '{text_column}' (dim={len(embeddings[0])})"
        )
