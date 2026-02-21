"""BERT embedding generation service using sentence-transformers.

This module provides a facade for BERT embedding operations, delegating to:
- EmbeddingGenerator: Core embedding generation
- SimilarityCalculator: Similarity computations
- DeviceManager: Device detection and management
"""

import logging
from typing import List, Optional, Union
import numpy as np
from sentence_transformers import SentenceTransformer

from .config import (
    BERT_MODEL_NAME,
    BERT_BATCH_SIZE,
    BERT_CACHE_DIR,
    NORMALIZE_EMBEDDINGS,
    DEVICE,
)
from .embedding_generator import EmbeddingGenerator
from .similarity_calculator import SimilarityCalculator
from .device_manager import DeviceManager

logger = logging.getLogger(__name__)


class BERTEmbeddingService:
    """Unified service for BERT embeddings and similarity computations.

    This service provides contextual embeddings for text data,
    useful for:
    - Semantic similarity search
    - Text clustering and classification
    - Document comparison
    - Feature extraction for ML models

    Architecture:
        This is a facade that delegates to specialized components:
        - EmbeddingGenerator: Generates embeddings
        - SimilarityCalculator: Computes similarities
        - DeviceManager: Manages device selection
    """

    def __init__(
        self,
        model_name: str = BERT_MODEL_NAME,
        device: Optional[str] = DEVICE,
        cache_dir: Optional[str] = None,
    ):
        """Initialize BERT embedding service.

        Args:
            model_name: Name of the sentence-transformers model
            device: Device to run model on ('cpu', 'cuda', 'mps'). Auto-detected if None
            cache_dir: Directory to cache downloaded models

        Raises:
            RuntimeError: If model loading fails
        """
        self.model_name = model_name
        self.device = device or DeviceManager.get_device()
        self.cache_dir = str(cache_dir or BERT_CACHE_DIR)

        logger.info("Initializing BERT Embedding Service")
        logger.info(f"Model: {model_name}")
        logger.info(f"Device: {self.device}")

        try:
            # Load sentence transformer model
            self.model = SentenceTransformer(
                model_name, device=self.device, cache_folder=self.cache_dir
            )

            # Initialize components
            self.generator = EmbeddingGenerator(self.model)
            self.similarity = SimilarityCalculator()

            logger.info(
                f"BERT model loaded successfully (embedding_dim={self.embedding_dimension})"
            )
        except Exception as e:
            logger.error(f"Failed to load BERT model: {e}", exc_info=True)
            raise RuntimeError(f"BERT model initialization failed: {e}")

    @property
    def embedding_dimension(self) -> int:
        """Get the embedding dimension of the model.

        Returns:
            Dimension of the embedding vectors
        """
        return self.generator.embedding_dimension

    def generate_embeddings(
        self,
        texts: Union[str, List[str]],
        batch_size: int = BERT_BATCH_SIZE,
        normalize: bool = NORMALIZE_EMBEDDINGS,
        show_progress: bool = False,
    ) -> np.ndarray:
        """Generate BERT embeddings for text(s).

        Delegates to EmbeddingGenerator.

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
        return self.generator.generate(
            texts=texts,
            batch_size=batch_size,
            normalize=normalize,
            show_progress=show_progress,
        )

    def compute_similarity(
        self, text1: str, text2: str, normalize: bool = True
    ) -> float:
        """Compute cosine similarity between two texts.

        Delegates to SimilarityCalculator.

        Args:
            text1: First text
            text2: Second text
            normalize: Whether to normalize embeddings (recommended for cosine similarity)

        Returns:
            Cosine similarity score between -1 and 1 (typically 0 to 1 when normalized)
        """
        embeddings = self.generate_embeddings([text1, text2], normalize=normalize)
        return self.similarity.cosine_similarity(
            embeddings[0], embeddings[1], normalize=normalize
        )

    def compute_similarity_matrix(
        self, texts: List[str], normalize: bool = True
    ) -> np.ndarray:
        """Compute pairwise similarity matrix for a list of texts.

        Delegates to SimilarityCalculator.

        Args:
            texts: List of text strings
            normalize: Whether to normalize embeddings

        Returns:
            numpy array of shape (n_texts, n_texts) with similarity scores
        """
        embeddings = self.generate_embeddings(texts, normalize=normalize)
        return self.similarity.similarity_matrix(embeddings)

    def find_most_similar(
        self, query_text: str, candidate_texts: List[str], top_k: int = 5
    ) -> List[tuple[int, float]]:
        """Find the most similar texts to a query.

        Delegates to SimilarityCalculator.

        Args:
            query_text: Query text to compare against
            candidate_texts: List of candidate texts to search
            top_k: Number of top results to return

        Returns:
            List of tuples (index, similarity_score) sorted by similarity descending
        """
        # Generate embeddings
        query_embedding = self.generate_embeddings(query_text, normalize=True)
        candidate_embeddings = self.generate_embeddings(candidate_texts, normalize=True)

        return self.similarity.find_top_k(
            query_embedding=query_embedding,
            candidate_embeddings=candidate_embeddings,
            top_k=top_k,
        )

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"BERTEmbeddingService("
            f"model={self.model_name}, "
            f"device={self.device}, "
            f"dim={self.embedding_dimension})"
        )

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        logger.info("BERT Embedding Service context closed")
