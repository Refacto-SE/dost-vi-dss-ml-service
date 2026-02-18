"""Configuration for NLP Pipeline."""

from typing import List
from app.core.config import settings

# Paths
CSV_DIR = settings.csv_dir
INPUT_CSV_PATH = CSV_DIR / "labeled_data_v1.csv"
OUTPUT_CSV_PATH = CSV_DIR / "processed_nlp_data.csv"

# spaCy Configuration
SPACY_MODEL = "en_core_web_sm"  # Default English model

# Processing Configuration
BATCH_SIZE = 100
DISABLE_COMPONENTS: List[str] = []  # List of pipeline components to disable if needed

# Column Configuration
TEXT_COLUMNS: List[str] = [
    "technological_aspect",
    "financial_aspect",
    "marketing_aspect",
    "management_aspect",
    "socio_economic_aspect",
]
