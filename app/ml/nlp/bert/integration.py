"""BERT integration layer for NLP pipeline."""

from typing import Optional
import logging


from .embeddings import BERTEmbeddingService
from .chunker import SemanticChunker

logger = logging.getLogger(__name__)


class BERTIntegration:
    """Manages BERT-related services with lazy loading."""

    def __init__(
        self,
        enable_embeddings: bool = False,
        enable_chunking: bool = False,
    ):
        """Initialize BERT integration.

        Args:
            enable_embeddings: Enable BERT embedding service
            enable_chunking: Enable semantic chunking service
        """
        self.enable_embeddings = enable_embeddings
        self.enable_chunking = enable_chunking

        self._embedding_service: Optional["BERTEmbeddingService"] = None
        self._chunker: Optional["SemanticChunker"] = None

        if enable_embeddings:
            logger.info("BERT embeddings enabled (will load on first use)")
        if enable_chunking:
            logger.info("Semantic chunking enabled (will load on first use)")

    @property
    def embedding_service(self) -> "BERTEmbeddingService":
        """Lazy load BERT embedding service.

        Returns:
            BERTEmbeddingService instance

        Raises:
            RuntimeError: If embeddings not enabled
            ImportError: If required packages not installed
        """
        if not self.enable_embeddings:
            raise RuntimeError(
                "BERT embeddings not enabled. Initialize with enable_embeddings=True"
            )

        if self._embedding_service is None:
            try:
                logger.info("Loading BERT embedding service...")
                from .embeddings import BERTEmbeddingService

                self._embedding_service = BERTEmbeddingService()
                logger.info("BERT embedding service loaded successfully")
            except ImportError:
                logger.error(
                    "Failed to import BERT service. "
                    "Install with: poetry add sentence-transformers torch"
                )
                raise ImportError(
                    "BERT embeddings require sentence-transformers. "
                    "Install with: poetry add sentence-transformers torch"
                )

        return self._embedding_service

    @property
    def chunker(self) -> "SemanticChunker":
        """Lazy load semantic chunker.

        Returns:
            SemanticChunker instance

        Raises:
            RuntimeError: If chunking not enabled
            ImportError: If required packages not installed
        """
        if not self.enable_chunking:
            raise RuntimeError(
                "Chunking not enabled. Initialize with enable_chunking=True"
            )

        if self._chunker is None:
            try:
                logger.info("Loading semantic chunker...")
                from .chunker import SemanticChunker

                self._chunker = SemanticChunker()
                logger.info("Semantic chunker loaded successfully")
            except ImportError:
                logger.error(
                    "Failed to import semantic chunker. "
                    "Install with: poetry add semantic-text-splitter"
                )
                raise ImportError(
                    "Semantic chunking requires semantic-text-splitter. "
                    "Install with: poetry add semantic-text-splitter"
                )

        return self._chunker

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"BERTIntegration("
            f"embeddings={self.enable_embeddings}, "
            f"chunking={self.enable_chunking})"
        )
