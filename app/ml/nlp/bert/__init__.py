"""BERT-based NLP processors for semantic embeddings and analysis."""

from .embeddings import BERTEmbeddingService
from .chunker import SemanticChunker
from .integration import BERTIntegration
from .config import (
    BERT_MODEL_NAME,
    BERT_BATCH_SIZE,
    CHUNK_CAPACITY,
    CHUNK_OVERLAP,
    SEMANTIC_THRESHOLD,
)

__all__ = [
    "BERTEmbeddingService",
    "SemanticChunker",
    "BERTIntegration",
    "BERT_MODEL_NAME",
    "BERT_BATCH_SIZE",
    "CHUNK_CAPACITY",
    "CHUNK_OVERLAP",
    "SEMANTIC_THRESHOLD",
]
