"""
BERT Feature Extractor
Generates BERT embeddings for aspect texts at inference time.
Uses the shared NLP pipeline's BERTEmbeddingService.
"""

import logging
from typing import Any, Dict

import numpy as np

from app.core.config import settings
from app.ml.nlp.bert.embeddings import BERTEmbeddingService
from app.ml.nlp.pca import load_pca_model
from app.modules.evaluation.constants import ASPECT_FIELDS, set_bert_embedding_dim

logger = logging.getLogger(__name__)
PCA_MODELS_DIR = settings.trained_models_dir / "pca_models"

_bert_service: BERTEmbeddingService | None = None


def _get_bert_service() -> BERTEmbeddingService:
    """Lazily load and cache the BERT embedding service."""
    global _bert_service
    if _bert_service is None:
        logger.info("Loading BERT embedding service for inference…")
        _bert_service = BERTEmbeddingService()
        set_bert_embedding_dim(_bert_service.embedding_dimension)
        logger.info(
            "BERT embedding service ready (dim=%d)", _bert_service.embedding_dimension
        )
    return _bert_service


class BERTFeatureExtractor:
    """Enriches extracted details with BERT embeddings for every aspect."""

    @staticmethod
    def _apply_pca_if_available(vec: np.ndarray, aspect_name: str) -> np.ndarray:
        """Apply a pre-fitted PCA model for the given aspect if present."""
        pca_path = PCA_MODELS_DIR / f"{aspect_name}_pca.pkl"
        if not pca_path.exists():
            logger.warning(
                "PCA model not found at %s, using raw 384-dim embedding", pca_path
            )
            return vec

        try:
            pca_model: Any = load_pca_model(pca_path)
            if pca_model is None:
                logger.warning(
                    "PCA transform failed for %s, using raw embedding: model unavailable",
                    aspect_name,
                )
                return vec

            reshaped_vec = np.array(vec).reshape(1, -1)
            return pca_model.transform(reshaped_vec)[0]
        except Exception as exc:
            logger.warning(
                "PCA transform failed for %s, using raw embedding: %s",
                aspect_name,
                exc,
            )
            return vec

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

        for text_key, emb_key in ASPECT_FIELDS:
            aspect_name = text_key.removesuffix("_aspect")
            text: str = extracted_details.get(text_key) or ""
            if text.strip():
                embedding: np.ndarray = service.generate_embeddings(text)
            else:
                embedding = np.zeros(dim, dtype=np.float32)

            # PCA intercept: reduce per-aspect BERT embedding before persisting.
            embedding = self._apply_pca_if_available(embedding, aspect_name)

            extracted_details[emb_key] = embedding
            all_embeddings.append(embedding)

        # Mean-pool across aspects for a single combined vector
        combined = np.mean(all_embeddings, axis=0).astype(np.float32)

        # PCA intercept: apply combined-vector PCA only when a dedicated model exists.
        combined_pca_path = PCA_MODELS_DIR / "bert_embeddings_pca.pkl"
        if combined_pca_path.exists():
            try:
                pca_model: Any = load_pca_model(combined_pca_path)
                if pca_model is not None:
                    combined = pca_model.transform(np.array(combined).reshape(1, -1))[0]
            except Exception as exc:
                logger.warning(
                    "PCA transform failed for combined bert_embeddings, using raw embedding: %s",
                    exc,
                )

        extracted_details["bert_embeddings"] = combined

        logger.info(
            "BERT embeddings generated for %d aspects (dim=%d)",
            len(ASPECT_FIELDS),
            dim,
        )
        return extracted_details
