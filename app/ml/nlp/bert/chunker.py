"""Semantic text chunking service using semantic-text-splitter."""

import logging
from typing import List, Optional, Dict, Any, overload, Literal
from semantic_text_splitter import TextSplitter
from sentence_transformers import SentenceTransformer

from .config import (
    BERT_MODEL_NAME,
    CHUNK_CAPACITY,
    CHUNK_OVERLAP,
    BERT_CACHE_DIR,
    DEVICE,
)

logger = logging.getLogger(__name__)


class SemanticChunker:
    """Service for semantic text chunking using embeddings-based splitting.

    This service intelligently splits text into chunks based on semantic coherence,
    ensuring that related content stays together while respecting size constraints.

    Use cases:
    - Document preprocessing for RAG (Retrieval Augmented Generation)
    - Long document analysis with BERT (avoiding token limits)
    - Semantic document segmentation
    - Context-aware text splitting for embeddings
    """

    def __init__(
        self,
        model_name: str = BERT_MODEL_NAME,
        capacity: int = CHUNK_CAPACITY,
        overlap: int = CHUNK_OVERLAP,
        device: Optional[str] = DEVICE,
        cache_dir: Optional[str] = None,
    ):
        """Initialize semantic chunker.

        Args:
            model_name: Name of the sentence-transformers model for embeddings
            capacity: Maximum number of characters per chunk
            overlap: Number of characters to overlap between chunks
            device: Device to run model on ('cpu', 'cuda', 'mps'). Auto-detected if None
            cache_dir: Directory to cache downloaded models

        Raises:
            RuntimeError: If model or splitter initialization fails
        """
        self.model_name = model_name
        self.capacity = capacity
        self.overlap = overlap
        self.device = device or self._get_device()
        self.cache_dir = str(cache_dir or BERT_CACHE_DIR)

        logger.info("Initializing Semantic Chunker")
        logger.info(f"Model: {model_name}")
        logger.info(f"Chunk capacity: {capacity} chars")
        logger.info(f"Overlap: {overlap} chars")

        try:
            # Load sentence transformer model for embeddings
            self.model = SentenceTransformer(
                model_name, device=self.device, cache_folder=self.cache_dir
            )
            logger.info("Sentence transformer model loaded")

            # Initialize semantic text splitter
            # Get the underlying HuggingFace tokenizer from the sentence transformer
            # sentence-transformers wraps the tokenizer, we need the raw tokenizer
            if hasattr(self.model.tokenizer, "_tokenizer"):
                # For newer versions of sentence-transformers
                hf_tokenizer = self.model.tokenizer._tokenizer
            elif hasattr(self.model.tokenizer, "backend_tokenizer"):
                # Alternative attribute name
                hf_tokenizer = self.model.tokenizer.backend_tokenizer
            else:
                # Fallback: load tokenizer directly from transformers
                from transformers import AutoTokenizer

                hf_tokenizer = AutoTokenizer.from_pretrained(
                    model_name, cache_dir=self.cache_dir
                ).backend_tokenizer

            self.splitter = TextSplitter.from_huggingface_tokenizer(
                hf_tokenizer, capacity=capacity, overlap=overlap
            )
            logger.info("Semantic text splitter initialized")

        except Exception as e:
            logger.error(f"Failed to initialize semantic chunker: {e}", exc_info=True)
            raise RuntimeError(f"Semantic chunker initialization failed: {e}")

    def chunk_text(
        self,
        text: str,
        return_metadata: bool = False,
    ) -> List[str] | List[Dict[str, Any]]:
        """Split text into semantic chunks.

        Args:
            text: Text to split into chunks
            return_metadata: If True, return chunks with metadata (position, length, etc.)

        Returns:
            List of text chunks, or list of chunk dictionaries with metadata

        Raises:
            ValueError: If text is empty or invalid
        """
        if not text or not text.strip():
            raise ValueError("Empty or invalid text provided")

        logger.debug(f"Chunking text of length {len(text)} characters")

        try:
            # Split text into semantic chunks
            chunks = self.splitter.chunks(text)

            if return_metadata:
                # Return chunks with metadata
                result = []
                char_offset = 0
                for idx, chunk in enumerate(chunks):
                    chunk_metadata = {
                        "chunk_id": idx,
                        "text": chunk,
                        "length": len(chunk),
                        "char_start": char_offset,
                        "char_end": char_offset + len(chunk),
                        "token_count": len(self.model.tokenizer.encode(chunk)),
                    }
                    result.append(chunk_metadata)
                    char_offset += len(chunk) - self.overlap

                logger.debug(f"Created {len(result)} chunks with metadata")
                return result
            else:
                # Return just the text chunks
                chunks_list = list(chunks)
                logger.debug(f"Created {len(chunks_list)} chunks")
                return chunks_list

        except Exception as e:
            logger.error(f"Error chunking text: {e}", exc_info=True)
            raise

    @overload
    def chunk_texts(
        self,
        texts: List[str],
        return_metadata: Literal[False] = False,
    ) -> List[List[str]]: ...

    @overload
    def chunk_texts(
        self,
        texts: List[str],
        return_metadata: Literal[True],
    ) -> List[List[Dict[str, Any]]]: ...

    def chunk_texts(
        self,
        texts: List[str],
        return_metadata: bool = False,
    ) -> List[List[str]] | List[List[Dict[str, Any]]]:
        """Split multiple texts into semantic chunks.

        Args:
            texts: List of texts to chunk
            return_metadata: If True, return chunks with metadata

        Returns:
            List of chunk lists, one for each input text

        Raises:
            ValueError: If texts list is empty
        """
        if not texts:
            raise ValueError("Empty text list provided")

        logger.debug(f"Chunking {len(texts)} texts")

        if return_metadata:
            results_meta: List[List[Dict[str, Any]]] = []
            for idx, text in enumerate(texts):
                try:
                    chunks: List[Dict[str, Any]] = self.chunk_text(  # type: ignore
                        text, return_metadata=True
                    )
                    results_meta.append(chunks)
                except Exception as e:
                    logger.warning(f"Failed to chunk text at index {idx}: {e}")
                    results_meta.append([])
            return results_meta
        else:
            results_str: List[List[str]] = []
            for idx, text in enumerate(texts):
                try:
                    chunks_str: List[str] = self.chunk_text(  # type: ignore
                        text, return_metadata=False
                    )
                    results_str.append(chunks_str)
                except Exception as e:
                    logger.warning(f"Failed to chunk text at index {idx}: {e}")
                    results_str.append([])
            return results_str

    def get_chunk_stats(self, text: str) -> Dict[str, Any]:
        """Get statistics about how text would be chunked.

        Args:
            text: Text to analyze

        Returns:
            Dictionary with chunking statistics

        Raises:
            ValueError: If text is empty or invalid
        """
        if not text or not text.strip():
            raise ValueError("Empty or invalid text provided")

        chunks = self.chunk_text(text, return_metadata=True)

        # Type assertion for mypy - we know chunks will be List[Dict[str, Any]]
        chunk_dicts: List[Dict[str, Any]] = chunks  # type: ignore

        chunk_lengths = [c["length"] for c in chunk_dicts]
        chunk_tokens = [c["token_count"] for c in chunk_dicts]

        stats = {
            "total_chars": len(text),
            "num_chunks": len(chunk_dicts),
            "avg_chunk_length": sum(chunk_lengths) / len(chunk_dicts)
            if chunk_dicts
            else 0,
            "min_chunk_length": min(chunk_lengths) if chunk_lengths else 0,
            "max_chunk_length": max(chunk_lengths) if chunk_lengths else 0,
            "total_tokens": sum(chunk_tokens),
            "avg_tokens_per_chunk": sum(chunk_tokens) / len(chunk_dicts)
            if chunk_dicts
            else 0,
        }

        return stats

    @staticmethod
    def _get_device() -> str:
        """Auto-detect best available device.

        Returns:
            Device string ('cuda', 'mps', or 'cpu')
        """
        try:
            import torch

            if torch.cuda.is_available():
                device = "cuda"
                logger.info(f"CUDA available: {torch.cuda.get_device_name(0)}")
            elif torch.backends.mps.is_available():
                device = "mps"
                logger.info("Apple MPS (Metal Performance Shaders) available")
            else:
                device = "cpu"
                logger.info("Using CPU (no GPU acceleration available)")
        except ImportError:
            device = "cpu"
            logger.info("PyTorch not available, using CPU")

        return device

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"SemanticChunker("
            f"model={self.model_name}, "
            f"capacity={self.capacity}, "
            f"overlap={self.overlap}, "
            f"device={self.device})"
        )

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        logger.info("Semantic Chunker context closed")
