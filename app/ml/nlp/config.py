"""Configuration for NLP Pipeline."""

from typing import List
from app.core.config import settings

# Paths
CSV_DIR = settings.csv_dir
INPUT_CSV_PATH = CSV_DIR / "data_cleaned.csv"
OUTPUT_CSV_PATH = CSV_DIR / "processed_nlp_data.csv"

# spaCy Configuration
SPACY_MODEL = "en_core_web_trf"  # Default English model

# Processing Configuration
BATCH_SIZE = 25
DISABLE_COMPONENTS: List[str] = []  # List of pipeline components to disable if needed

# BERT Configuration
ENABLE_BERT = True
INCLUDE_BERT_EMBEDDINGS = True  # Whether to include BERT embeddings in output

# Column Configuration
TEXT_COLUMNS: List[str] = [
    "technological_aspect",
    "financial_aspect",
    "marketing_aspect",
    "management_aspect",
    "socio_economic_aspect",
]
