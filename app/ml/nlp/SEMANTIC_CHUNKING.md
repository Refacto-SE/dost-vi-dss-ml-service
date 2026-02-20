# Semantic Text Chunking

This module provides intelligent text chunking using semantic embeddings from `semantic-text-splitter`. Unlike simple character-based or sentence-based splitting, semantic chunking uses the underlying BERT model's tokenizer to create chunks that respect semantic boundaries while maintaining optimal size.

## Overview

The `SemanticChunker` intelligently splits long texts into smaller, semantically coherent chunks that:

- Respect token limits (important for BERT models with 512 token max)
- Maintain context through configurable overlap
- Preserve semantic coherence using embeddings-aware splitting
- Provide detailed metadata about chunk positions and sizes

## Key Features

- **Token-aware chunking**: Uses the BERT tokenizer to ensure chunks fit within model constraints
- **Configurable capacity**: Set maximum characters per chunk
- **Context preservation**: Overlap between chunks maintains continuity
- **Metadata support**: Get detailed information about each chunk
- **Batch processing**: Chunk multiple documents efficiently
- **Statistics**: Analyze chunking behavior before processing

## Installation

The semantic chunker requires `semantic-text-splitter`:

```bash
poetry add semantic-text-splitter
```

This package is already included in the project dependencies.

## Usage

### Basic Chunking

```python
from app.ml.nlp.bert.chunker import SemanticChunker

# Initialize chunker
chunker = SemanticChunker(
    capacity=512,  # Max characters per chunk
    overlap=50,    # Characters to overlap between chunks
)

# Chunk text
text = "Your long document text here..."
chunks = chunker.chunk_text(text)

print(f"Created {len(chunks)} chunks")
for i, chunk in enumerate(chunks):
    print(f"Chunk {i}: {len(chunk)} characters")
```

### Chunking with Metadata

```python
# Get detailed metadata for each chunk
chunks_with_metadata = chunker.chunk_text(text, return_metadata=True)

for chunk in chunks_with_metadata:
    print(f"Chunk {chunk['chunk_id']}:")
    print(f"  Text: {chunk['text'][:50]}...")
    print(f"  Length: {chunk['length']} chars")
    print(f"  Tokens: {chunk['token_count']}")
    print(f"  Position: {chunk['char_start']}-{chunk['char_end']}")
```

### Integration with NLP Pipeline

```python
from app.ml.nlp.nlp_pipeline import NLPPipeline

# Initialize pipeline with chunking enabled
pipeline = NLPPipeline(
    enable_chunking=True,
    enable_bert=True  # Optional: for embeddings
)

# Access chunker through pipeline
chunks = pipeline.semantic_chunker.chunk_text(long_document)

# Process each chunk with BERT
for chunk in chunks:
    embeddings = pipeline.bert_service.generate_embeddings(chunk)
    # Process embeddings...
```

### Batch Processing

```python
# Chunk multiple documents at once
documents = [
    "First document...",
    "Second document...",
    "Third document..."
]

batch_chunks = chunker.chunk_texts(documents, return_metadata=True)

for i, doc_chunks in enumerate(batch_chunks):
    print(f"Document {i}: {len(doc_chunks)} chunks")
```

### Analyzing Chunking Behavior

```python
# Get statistics before processing
stats = chunker.get_chunk_stats(text)

print(f"Total characters: {stats['total_chars']}")
print(f"Number of chunks: {stats['num_chunks']}")
print(f"Average chunk length: {stats['avg_chunk_length']:.1f} chars")
print(f"Min/Max length: {stats['min_chunk_length']}/{stats['max_chunk_length']}")
print(f"Total tokens: {stats['total_tokens']}")
print(f"Average tokens per chunk: {stats['avg_tokens_per_chunk']:.1f}")
```

## Configuration

### Default Configuration

The default configuration is in `app/ml/nlp/bert/config.py`:

```python
# Semantic Chunking Configuration
CHUNK_CAPACITY = 512      # Maximum characters per chunk
CHUNK_OVERLAP = 50        # Characters to overlap between chunks
SEMANTIC_THRESHOLD = 0.5  # Similarity threshold for semantic splitting
```

### Custom Configuration

```python
from app.ml.nlp.bert.chunker import SemanticChunker

# Custom chunker instance
chunker = SemanticChunker(
    model_name="sentence-transformers/all-mpnet-base-v2",  # Different model
    capacity=256,      # Smaller chunks
    overlap=25,        # Less overlap
    device="cuda",     # Use GPU
)
```

## Use Cases

### 1. Document Preprocessing for RAG

```python
def prepare_document_for_rag(document: str) -> list[dict]:
    """Prepare document chunks for RAG retrieval."""
    chunker = SemanticChunker(capacity=512, overlap=50)

    chunks_with_metadata = chunker.chunk_text(
        document,
        return_metadata=True
    )

    # Generate embeddings for each chunk
    pipeline = NLPPipeline(enable_bert=True)
    for chunk in chunks_with_metadata:
        chunk['embedding'] = pipeline.bert_service.generate_embeddings(
            chunk['text']
        )

    return chunks_with_metadata
```

### 2. Long Document Analysis

```python
def analyze_long_document(document: str) -> dict:
    """Analyze document that exceeds BERT token limits."""
    chunker = SemanticChunker()
    chunks = chunker.chunk_text(document)

    # Process each chunk independently
    results = []
    pipeline = NLPPipeline(enable_bert=True)

    for chunk in chunks:
        embedding = pipeline.bert_service.generate_embeddings(chunk)
        results.append({
            'chunk': chunk,
            'embedding': embedding
        })

    return {
        'total_chunks': len(chunks),
        'chunk_results': results
    }
```

### 3. Semantic Document Segmentation

```python
def segment_by_semantics(document: str) -> list[str]:
    """Create semantically coherent document segments."""
    chunker = SemanticChunker(
        capacity=1024,  # Larger chunks
        overlap=100     # More overlap for context
    )

    stats = chunker.get_chunk_stats(document)
    print(f"Will create {stats['num_chunks']} segments")

    return chunker.chunk_text(document)
```

## API Reference

### SemanticChunker

#### Constructor

```python
SemanticChunker(
    model_name: str = BERT_MODEL_NAME,
    capacity: int = CHUNK_CAPACITY,
    overlap: int = CHUNK_OVERLAP,
    device: Optional[str] = DEVICE,
    cache_dir: Optional[str] = None,
)
```

**Parameters:**

- `model_name`: Sentence transformer model name (default: from config)
- `capacity`: Maximum characters per chunk (default: 512)
- `overlap`: Characters to overlap between chunks (default: 50)
- `device`: Device for model ('cpu', 'cuda', 'mps', or None for auto-detect)
- `cache_dir`: Directory to cache models (default: `trained_models/bert_cache`)

#### Methods

##### chunk_text()

```python
chunk_text(
    text: str,
    return_metadata: bool = False,
) -> List[str] | List[Dict[str, Any]]
```

Split text into semantic chunks.

**Parameters:**

- `text`: Text to split
- `return_metadata`: If True, return chunks with metadata

**Returns:** List of text chunks or list of chunk dictionaries

##### chunk_texts()

```python
chunk_texts(
    texts: List[str],
    return_metadata: bool = False,
) -> List[List[str]] | List[List[Dict[str, Any]]]
```

Split multiple texts into chunks.

**Parameters:**

- `texts`: List of texts to chunk
- `return_metadata`: If True, return chunks with metadata

**Returns:** List of chunk lists

##### get_chunk_stats()

```python
get_chunk_stats(text: str) -> Dict[str, Any]
```

Get statistics about text chunking.

**Parameters:**

- `text`: Text to analyze

**Returns:** Dictionary with statistics:

- `total_chars`: Total character count
- `num_chunks`: Number of chunks
- `avg_chunk_length`: Average chunk length
- `min_chunk_length`: Smallest chunk length
- `max_chunk_length`: Largest chunk length
- `total_tokens`: Total token count
- `avg_tokens_per_chunk`: Average tokens per chunk

## Performance Considerations

### Chunk Size

- **Smaller chunks (256-512 chars)**: Better for fine-grained retrieval, more chunks to process
- **Larger chunks (1024-2048 chars)**: Better context, fewer chunks, may exceed token limits

### Overlap

- **Small overlap (25-50 chars)**: Less redundancy, faster processing
- **Large overlap (100-200 chars)**: Better context preservation, more redundancy

### Device Selection

```python
# CPU (slowest, most compatible)
chunker = SemanticChunker(device="cpu")

# CUDA GPU (fastest if available)
chunker = SemanticChunker(device="cuda")

# Apple Silicon GPU (fast on M1/M2/M3)
chunker = SemanticChunker(device="mps")

# Auto-detect (recommended)
chunker = SemanticChunker(device=None)
```

## Examples

See `app/ml/nlp/examples/chunking_example.py` for complete working examples.

Run the examples:

```bash
poetry run python -m app.ml.nlp.examples.chunking_example
```

## Technical Details

### How It Works

1. **Tokenizer-based splitting**: Uses the BERT model's tokenizer to understand token boundaries
2. **Capacity management**: Ensures chunks don't exceed the specified character limit
3. **Overlap handling**: Maintains context by including overlapping content from adjacent chunks
4. **Metadata tracking**: Records position, length, and token counts for each chunk

### Advantages Over Simple Splitting

- ✅ **Token-aware**: Respects model token limits
- ✅ **Semantic coherence**: Splits at natural boundaries
- ✅ **Context preservation**: Configurable overlap maintains continuity
- ✅ **Metadata support**: Full information about chunk positions
- ✅ **Efficient**: Uses optimized tokenizer from sentence-transformers

### Comparison with Alternatives

| Method                | Pros                            | Cons                                      |
| --------------------- | ------------------------------- | ----------------------------------------- |
| **Character split**   | Simple, fast                    | No semantic awareness, may split mid-word |
| **Sentence split**    | Natural boundaries              | Variable sizes, may exceed limits         |
| **Semantic chunking** | Token-aware, semantic coherence | Requires model, slightly slower           |

## Troubleshooting

### Import Errors

```python
ImportError: semantic-text-splitter not installed
```

**Solution:**

```bash
poetry add semantic-text-splitter
```

### Out of Memory

If chunking very large documents causes memory issues:

```python
# Process in smaller batches
texts = [...]  # Large list of documents
batch_size = 10

for i in range(0, len(texts), batch_size):
    batch = texts[i:i+batch_size]
    chunks = chunker.chunk_texts(batch)
    # Process chunks...
```

### Token Limit Exceeded

If chunks still exceed BERT token limits:

```python
# Reduce chunk capacity
chunker = SemanticChunker(
    capacity=256,  # Smaller than default 512
    overlap=25
)
```

## References

- [semantic-text-splitter on PyPI](https://pypi.org/project/semantic-text-splitter/)
- [sentence-transformers Documentation](https://www.sbert.net/)
- [BERT Architecture](../../../BERT_ARCHITECTURE.md)
