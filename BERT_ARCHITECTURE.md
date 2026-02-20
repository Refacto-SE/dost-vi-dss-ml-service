# NLP Pipeline with BERT - Architecture Diagram

## Overall Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        NLP Pipeline                              │
│                                                                   │
│  ┌──────────────────┐              ┌──────────────────┐         │
│  │  spaCy Module    │              │   BERT Module    │         │
│  │                  │              │   (Optional)     │         │
│  │ ┌──────────────┐ │              │ ┌──────────────┐ │         │
│  │ │ Sentence     │ │              │ │ Embedding    │ │         │
│  │ │ Tokenizer    │ │              │ │ Service      │ │         │
│  │ └──────────────┘ │              │ │              │ │         │
│  │                  │              │ │ - Generate   │ │         │
│  │ ┌──────────────┐ │              │ │   Embeddings │ │         │
│  │ │ Word         │ │              │ │ - Similarity │ │         │
│  │ │ Tokenizer    │ │              │ │ - Search     │ │         │
│  │ └──────────────┘ │              │ └──────────────┘ │         │
│  │                  │              │                  │         │
│  │ ┌──────────────┐ │              │                  │         │
│  │ │ POS Tagger   │ │              │                  │         │
│  │ └──────────────┘ │              │                  │         │
│  └──────────────────┘              └──────────────────┘         │
│          │                                   │                   │
│          └───────────────┬───────────────────┘                   │
│                          │                                       │
│                          ▼                                       │
│                 ┌─────────────────┐                             │
│                 │  process_text() │                             │
│                 │       or        │                             │
│                 │process_dataframe│                             │
│                 └─────────────────┘                             │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow for DataFrame Processing

```
Input DataFrame
     │
     ▼
┌─────────────────────────────────────────────────┐
│  technological_aspect                            │
│  financial_aspect                                │
│  marketing_aspect                                │
│  management_aspect                               │
│  socio_economic_aspect                           │
└─────────────────────────────────────────────────┘
     │
     ▼
┌───────────────────────────────────────────────────────────────┐
│             NLPPipeline.process_dataframe()                    │
│                                                                 │
│  For each text column:                                         │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │  1. spaCy Processing (row-by-row)                        │ │
│  │     ├─> Sentence Tokenization                            │ │
│  │     ├─> Word Tokenization                                │ │
│  │     └─> POS Tagging                                      │ │
│  │                                                           │ │
│  │  2. BERT Processing (batch)                              │ │
│  │     └─> Generate Embeddings (if enabled)                 │ │
│  └──────────────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────────────┘
     │
     ▼
Output DataFrame
┌──────────────────────────────────────────────────────────────┐
│  Original Columns +                                           │
│                                                                │
│  technological_sentences                                       │
│  technological_word_tokens                                     │
│  technological_pos_tags                                        │
│  technological_bert_embeddings     ← 384-dim vector           │
│                                                                │
│  financial_sentences                                           │
│  financial_word_tokens                                         │
│  financial_pos_tags                                            │
│  financial_bert_embeddings         ← 384-dim vector           │
│                                                                │
│  ... (3 more aspects)                                          │
└──────────────────────────────────────────────────────────────┘
```

## Module Structure

```
app/ml/nlp/
│
├── processors/              # spaCy-based processors
│   ├── __init__.py
│   ├── sentence_tokenizer.py
│   ├── word_tokenizer.py
│   └── pos_tagger.py
│
├── bert/                    # BERT-based processors
│   ├── __init__.py
│   ├── config.py           # BERT configuration
│   ├── embeddings.py       # Core BERT service
│   ├── examples.py         # Usage examples
│   └── README.md           # Documentation
│
├── nlp_pipeline.py         # Main pipeline orchestrator
├── config.py               # Pipeline configuration
├── main.py                 # CLI entry point
└── utils.py                # Helper functions
```

## Configuration Flow

```
┌─────────────────────────────────────────────────────────┐
│  app/ml/nlp/config.py                                    │
│  ─────────────────────                                   │
│  ENABLE_BERT = True/False           ─┐                   │
│  INCLUDE_BERT_EMBEDDINGS = True     │                   │
│  TEXT_COLUMNS = [...]               │                   │
└──────────────────────────────────────┼───────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────┐
│  app/ml/nlp/main.py                                      │
│  ───────────────────                                     │
│  pipeline = NLPPipeline(enable_bert=ENABLE_BERT)        │
│  pipeline.process_dataframe(                             │
│      df, columns,                                        │
│      include_bert_embeddings=INCLUDE_BERT_EMBEDDINGS    │
│  )                                                        │
└─────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────┐
│  app/ml/nlp/bert/config.py                              │
│  ──────────────────────────                              │
│  BERT_MODEL_NAME = "..."                                 │
│  BERT_BATCH_SIZE = 32                                    │
│  DEVICE = None (auto-detect)                             │
└─────────────────────────────────────────────────────────┘
```

## Processing Timeline

```
Time ─────────────────────────────────────────────────────────►

Pipeline Init:
  ├─ Load spaCy model                    [✓]
  └─ Initialize BERT (lazy)              [waiting...]

Processing Row 1:
  ├─ spaCy: Tokenize                     [✓]
  ├─ spaCy: POS Tag                      [✓]
  └─ BERT: (batched later)

Processing Row 2:
  ├─ spaCy: Tokenize                     [✓]
  ├─ spaCy: POS Tag                      [✓]
  └─ BERT: (batched later)

...

Processing Row N:
  ├─ spaCy: Tokenize                     [✓]
  ├─ spaCy: POS Tag                      [✓]
  └─ BERT: (batched later)

BERT Batch Processing:
  ├─ Load BERT model (first time)        [✓]
  ├─ Generate embeddings (rows 1-N)      [✓]
  └─ Store results                       [✓]

Save Results:
  └─ Write to CSV                        [✓]
```

## Memory Usage

```
                    spaCy Only    +BERT
─────────────────────────────────────────
Model Memory:        ~50 MB      ~250 MB
Processing Memory:   ~100 MB     ~500 MB
Total (approx):      ~150 MB     ~750 MB

* BERT model loads lazily when first used
* Embeddings stored as lists in DataFrame
* Use batch processing for efficiency
```

## API Integration Example

```
FastAPI Backend (NestJS)
     │
     ▼
┌─────────────────────────────────┐
│  POST /api/v1/evaluate           │
│  ─────────────────────           │
│  {                                │
│    "technological_aspect": "...", │
│    "financial_aspect": "...",     │
│    ...                            │
│  }                                │
└─────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────┐
│  EvaluationService               │
│  ──────────────────              │
│  - Validate input                │
│  - Call NLP Pipeline             │
│  - Extract features              │
└─────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────┐
│  NLPPipeline                     │
│  ───────────                     │
│  - Process text                  │
│  - Generate embeddings           │
│  - Return structured data        │
└─────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────┐
│  Response                        │
│  ────────                        │
│  {                                │
│    "score": 0.85,                │
│    "features": {                 │
│      "tech_embedding": [...],    │
│      "tokens": [...],            │
│      ...                         │
│    }                             │
│  }                               │
└─────────────────────────────────┘
```

## Decision Tree: When to Use BERT?

```
Need semantic understanding?
    │
    ├─ No ──> Use spaCy only
    │         (faster, less memory)
    │
    └─ Yes
        │
        ├─ Similarity search?     ──> BERT ✓
        ├─ Clustering?            ──> BERT ✓
        ├─ Duplicate detection?   ──> BERT ✓
        ├─ Semantic features?     ──> BERT ✓
        └─ Just tokens/POS?       ──> spaCy only
```
