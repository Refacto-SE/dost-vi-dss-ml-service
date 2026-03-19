"""Core BERT embedding generation."""

import logging
from typing import List, Union
import numpy as np
from sentence_transformers import SentenceTransformer

from .config import BERT_BATCH_SIZE, NORMALIZE_EMBEDDINGS

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """Generates BERT embeddings for text."""

    def __init__(self, model: SentenceTransformer):
        """Initialize with a loaded SentenceTransformer model.

        Args:
            model: Loaded SentenceTransformer instance
        """
        self.model = model

    @property
    def embedding_dimension(self) -> int:
        """Get the embedding dimension of the model.

        Returns:
            Dimension of the embedding vectors
        """
        dim = self.model.get_sentence_embedding_dimension()
        return dim if dim is not None else 0

    def generate(
        self,
        texts: Union[str, List[str]],
        batch_size: int = BERT_BATCH_SIZE,
        normalize: bool = NORMALIZE_EMBEDDINGS,
        show_progress: bool = False,
    ) -> np.ndarray:
        """Generate BERT embeddings for text(s).

        Args:
            texts: Single text string or list of text strings
            batch_size: Number of texts to process in each batch
            normalize: Whether to normalize embeddings to unit length
            show_progress: Whether to show progress bar

        Returns:
            numpy array of embeddings:
                - Single text: shape (embedding_dim,)
                - Multiple texts: shape (n_texts, embedding_dim)

        Raises:
            ValueError: If texts is empty or invalid
        """
        # Handle single string input
        if isinstance(texts, str):
            texts = [texts]
            return_single = True
        else:
            return_single = False

        if not texts:
            raise ValueError("Empty text list provided")

        # Filter out None/empty strings
        valid_texts = [str(text) if text else "" for text in texts]

        logger.debug(f"Generating embeddings for {len(valid_texts)} texts")

        try:
            embeddings = self.model.encode(
                valid_texts,
                batch_size=batch_size,
                show_progress_bar=show_progress,
                normalize_embeddings=normalize,
                convert_to_numpy=True,
            )

            # Return single embedding if single text was provided
            if return_single:
                return embeddings[0]

            return embeddings

        except Exception as e:
            logger.error(f"Error generating embeddings: {e}", exc_info=True)
            raise RuntimeError(f"Embedding generation failed: {e}")

    def __repr__(self) -> str:
        """String representation."""
        return f"EmbeddingGenerator(dim={self.embedding_dimension})"
