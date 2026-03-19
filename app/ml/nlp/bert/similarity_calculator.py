"""Similarity computation utilities for BERT embeddings."""

import numpy as np
from typing import List
import logging

logger = logging.getLogger(__name__)


class SimilarityCalculator:
    """Computes similarity metrics between embeddings."""

    @staticmethod
    def cosine_similarity(
        vec1: np.ndarray, vec2: np.ndarray, normalize: bool = True
    ) -> float:
        """Compute cosine similarity between two vectors.

        Args:
            vec1: First embedding vector
            vec2: Second embedding vector
            normalize: Whether vectors are already normalized

        Returns:
            Cosine similarity score between -1 and 1
        """
        similarity = np.dot(vec1, vec2)

        if not normalize:
            # Normalize if not already normalized
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            if norm1 > 0 and norm2 > 0:
                similarity = similarity / (norm1 * norm2)

        return float(similarity)

    @staticmethod
    def similarity_matrix(embeddings: np.ndarray) -> np.ndarray:
        """Compute pairwise similarity matrix.

        Args:
            embeddings: Array of embeddings (n_texts, embedding_dim)

        Returns:
            Similarity matrix of shape (n_texts, n_texts)
        """
        # Compute cosine similarity matrix
        similarity_matrix = np.dot(embeddings, embeddings.T)
        return similarity_matrix

    @staticmethod
    def find_top_k(
        query_embedding: np.ndarray,
        candidate_embeddings: np.ndarray,
        top_k: int = 5,
    ) -> List[tuple[int, float]]:
        """Find top-k most similar embeddings.

        Args:
            query_embedding: Query embedding vector
            candidate_embeddings: Array of candidate embeddings
            top_k: Number of top results to return

        Returns:
            List of (index, similarity_score) tuples sorted by similarity descending
        """
        # Compute similarities
        similarities = np.dot(candidate_embeddings, query_embedding)

        # Get top-k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]

        # Return (index, score) tuples
        results = [(int(idx), float(similarities[idx])) for idx in top_indices]

        return results

    @staticmethod
    def batch_similarity(
        embeddings1: np.ndarray,
        embeddings2: np.ndarray,
    ) -> np.ndarray:
        """Compute pairwise similarities between two sets of embeddings.

        Args:
            embeddings1: First set of embeddings (n1, embedding_dim)
            embeddings2: Second set of embeddings (n2, embedding_dim)

        Returns:
            Similarity matrix of shape (n1, n2)
        """
        return np.dot(embeddings1, embeddings2.T)
