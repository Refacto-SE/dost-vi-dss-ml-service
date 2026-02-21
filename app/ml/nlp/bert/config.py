"""BERT configuration for embeddings and semantic analysis."""

from pathlib import Path


# Model Configuration
BERT_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"  # Fast, efficient model
# Alternatives:
# - "sentence-transformers/all-mpnet-base-v2"  # Best quality, slower
# - "sentence-transformers/paraphrase-MiniLM-L6-v2"  # Good for paraphrase detection

# Processing Configuration
BERT_BATCH_SIZE = 32
BERT_MAX_SEQ_LENGTH = 512

# Cache directory for model downloads
BERT_CACHE_DIR = Path("trained_models/bert_cache")

# Embedding Configuration
NORMALIZE_EMBEDDINGS = True  # Normalize to unit length for cosine similarity
CONVERT_TO_NUMPY = True  # Convert tensors to numpy arrays

# Device Configuration (auto-detected if None)
DEVICE = None  # Options: 'cpu', 'cuda', 'mps', None (auto-detect)

# Semantic Chunking Configuration
CHUNK_CAPACITY = 512  # Maximum characters per chunk (aligns with BERT_MAX_SEQ_LENGTH)
CHUNK_OVERLAP = 50  # Characters to overlap between chunks for context preservation
SEMANTIC_THRESHOLD = 0.5  # Similarity threshold for semantic splitting (0-1)
