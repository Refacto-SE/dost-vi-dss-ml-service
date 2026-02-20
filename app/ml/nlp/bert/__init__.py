"""BERT-based NLP processors for semantic embeddings and analysis."""

from .embeddings import BERTEmbeddingService
from .chunker import SemanticChunker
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
    "BERT_MODEL_NAME",
    "BERT_BATCH_SIZE",
    "CHUNK_CAPACITY",
    "CHUNK_OVERLAP",
    "SEMANTIC_THRESHOLD",
]
