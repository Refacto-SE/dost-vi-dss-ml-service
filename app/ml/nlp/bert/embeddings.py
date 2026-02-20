"""BERT embedding generation service using sentence-transformers."""

import logging
from typing import List, Optional, Union
import numpy as np
from sentence_transformers import SentenceTransformer
import torch

from .config import (
    BERT_MODEL_NAME,
    BERT_BATCH_SIZE,
    BERT_CACHE_DIR,
    NORMALIZE_EMBEDDINGS,
    DEVICE,
)

logger = logging.getLogger(__name__)


class BERTEmbeddingService:
    """Service for generating BERT embeddings using sentence-transformers.

    This service provides contextual embeddings for text data,
    useful for:
    - Semantic similarity search
    - Text clustering and classification
    - Document comparison
    - Feature extraction for ML models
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
        self.device = device or self._get_device()
        self.cache_dir = str(cache_dir or BERT_CACHE_DIR)

        logger.info("Initializing BERT Embedding Service")
        logger.info(f"Model: {model_name}")
        logger.info(f"Device: {self.device}")

        try:
            self.model = SentenceTransformer(
                model_name, device=self.device, cache_folder=self.cache_dir
            )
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
        dim = self.model.get_sentence_embedding_dimension()
        return dim if dim is not None else 0

    def generate_embeddings(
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
                normalize_embeddings=normalize,
                show_progress_bar=show_progress,
                convert_to_numpy=True,
            )

            logger.debug(f"Generated embeddings shape: {embeddings.shape}")

            # Return single embedding if single text was provided
            if return_single:
                return embeddings[0]

            return embeddings

        except Exception as e:
            logger.error(f"Error generating embeddings: {e}", exc_info=True)
            raise

    def compute_similarity(
        self, text1: str, text2: str, normalize: bool = True
    ) -> float:
        """Compute cosine similarity between two texts.

        Args:
            text1: First text
            text2: Second text
            normalize: Whether to normalize embeddings (recommended for cosine similarity)

        Returns:
            Cosine similarity score between -1 and 1 (typically 0 to 1 when normalized)
        """
        embeddings = self.generate_embeddings([text1, text2], normalize=normalize)

        # Compute cosine similarity
        similarity = np.dot(embeddings[0], embeddings[1])

        if not normalize:
            # Normalize manually if embeddings weren't normalized
            norm1 = np.linalg.norm(embeddings[0])
            norm2 = np.linalg.norm(embeddings[1])
            similarity = similarity / (norm1 * norm2)

        return float(similarity)

    def compute_similarity_matrix(
        self, texts: List[str], normalize: bool = True
    ) -> np.ndarray:
        """Compute pairwise similarity matrix for a list of texts.

        Args:
            texts: List of text strings
            normalize: Whether to normalize embeddings

        Returns:
            numpy array of shape (n_texts, n_texts) with similarity scores
        """
        embeddings = self.generate_embeddings(texts, normalize=normalize)

        # Compute cosine similarity matrix
        similarity_matrix = np.dot(embeddings, embeddings.T)

        return similarity_matrix

    def find_most_similar(
        self, query_text: str, candidate_texts: List[str], top_k: int = 5
    ) -> List[tuple[int, float]]:
        """Find the most similar texts to a query.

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

        # Compute similarities
        similarities = np.dot(candidate_embeddings, query_embedding)

        # Get top-k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]

        # Return (index, score) tuples
        results = [(int(idx), float(similarities[idx])) for idx in top_indices]

        return results

    @staticmethod
    def _get_device() -> str:
        """Auto-detect best available device.

        Returns:
            Device string ('cuda', 'mps', or 'cpu')
        """
        if torch.cuda.is_available():
            device = "cuda"
            logger.info(f"CUDA available: {torch.cuda.get_device_name(0)}")
        elif torch.backends.mps.is_available():
            device = "mps"
            logger.info("Apple MPS (Metal Performance Shaders) available")
        else:
            device = "cpu"
            logger.info("Using CPU (no GPU acceleration available)")

        return device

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
