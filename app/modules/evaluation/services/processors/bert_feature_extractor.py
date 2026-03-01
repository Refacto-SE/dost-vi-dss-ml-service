"""
BERT Feature Extractor
Generates BERT embeddings for aspect texts at inference time.
Uses the shared NLP pipeline's BERTEmbeddingService.
"""

import logging
from typing import Any, Dict

import numpy as np

from app.ml.nlp.bert.embeddings import BERTEmbeddingService

logger = logging.getLogger(__name__)

_bert_service: BERTEmbeddingService | None = None


def _get_bert_service() -> BERTEmbeddingService:
    """Lazily load and cache the BERT embedding service."""
    global _bert_service
    if _bert_service is None:
        logger.info("Loading BERT embedding service for inference…")
        _bert_service = BERTEmbeddingService()
        logger.info(
            "BERT embedding service ready (dim=%d)", _bert_service.embedding_dimension
        )
    return _bert_service


# The five aspect text fields and their corresponding embedding keys
_ASPECT_FIELDS = [
    ("marketing_aspect", "marketing_bert_embeddings"),
    ("technological_aspect", "technological_bert_embeddings"),
    ("financial_aspect", "financial_bert_embeddings"),
    ("management_aspect", "management_bert_embeddings"),
    ("socio_economic_aspect", "socio_economic_bert_embeddings"),
]


class BERTFeatureExtractor:
    """Enriches extracted details with BERT embeddings for every aspect."""

    def enrich(self, extracted_details: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate BERT embeddings for each aspect text and add them to the dict.

        Also creates a combined ``bert_embeddings`` key (mean-pooled across
        aspects) for evaluators that expect a single embedding vector.

        Args:
            extracted_details: Dictionary produced by DocumentExtractor.to_dict()

        Returns:
            The same dictionary, augmented with ``*_bert_embeddings`` and
            ``bert_embeddings`` keys.
        """
        service = _get_bert_service()
        dim = service.embedding_dimension

        all_embeddings: list[np.ndarray] = []

        for text_key, emb_key in _ASPECT_FIELDS:
            text: str = extracted_details.get(text_key) or ""
            if text.strip():
                embedding: np.ndarray = service.generate_embeddings(text)
            else:
                embedding = np.zeros(dim, dtype=np.float32)

            extracted_details[emb_key] = embedding
            all_embeddings.append(embedding)

        # Mean-pool across aspects for a single combined vector
        combined = np.mean(all_embeddings, axis=0).astype(np.float32)
        extracted_details["bert_embeddings"] = combined

        logger.info(
            "BERT embeddings generated for %d aspects (dim=%d)",
            len(_ASPECT_FIELDS),
            dim,
        )
        return extracted_details
