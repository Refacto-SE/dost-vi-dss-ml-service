"""BERT configuration — backward-compatibility shim.

All BERT settings are now consolidated in ``app.core.config.Settings``.
These module-level constants delegate to the global settings instance
so existing imports continue to work.
"""

from app.core.config import settings

# Model Configuration
BERT_MODEL_NAME = settings.bert_model_name

# Processing Configuration
BERT_BATCH_SIZE = settings.bert_batch_size
BERT_MAX_SEQ_LENGTH = settings.bert_max_seq_length

# Cache directory for model downloads
BERT_CACHE_DIR = settings.bert_cache_dir

# Embedding Configuration
NORMALIZE_EMBEDDINGS = settings.bert_normalize_embeddings
CONVERT_TO_NUMPY = settings.bert_convert_to_numpy

# Device Configuration (auto-detected if None)
DEVICE = settings.bert_device

# Semantic Chunking Configuration
CHUNK_CAPACITY = settings.chunk_capacity
CHUNK_OVERLAP = settings.chunk_overlap
SEMANTIC_THRESHOLD = settings.semantic_threshold
