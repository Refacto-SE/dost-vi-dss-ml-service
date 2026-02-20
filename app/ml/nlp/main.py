"""Main entry point for NLP Pipeline processing."""

import logging.config
import tomllib
from pathlib import Path

from .nlp_pipeline import NLPPipeline
from .utils import load_csv, save_csv
from .config import (
    INPUT_CSV_PATH,
    OUTPUT_CSV_PATH,
    TEXT_COLUMNS,
    SPACY_MODEL,
    ENABLE_BERT,
    INCLUDE_BERT_EMBEDDINGS,
)

logger = logging.getLogger(__name__)


def main():
    """Main function to run the NLP pipeline on CSV data."""
    # Setup logging
    config_path = Path(__file__).parents[3] / "logging.toml"
    if config_path.is_file():
        with config_path.open("rb") as f:
            logging.config.dictConfig(tomllib.load(f))
    else:
        logging.basicConfig(level=logging.INFO)

    logger.info("Starting NLP Pipeline processing")

    try:
        # Load input data
        df = load_csv(INPUT_CSV_PATH)
        logger.info(f"Loaded data with {len(df)} rows")

        # Validate text columns exist
        available_columns = [col for col in TEXT_COLUMNS if col in df.columns]
        missing_columns = [col for col in TEXT_COLUMNS if col not in df.columns]

        if missing_columns:
            logger.warning(f"Columns not found in data: {missing_columns}")

        if not available_columns:
            logger.error("No text columns found in data")
            return

        logger.info(
            f"Processing {len(available_columns)} text columns: {available_columns}"
        )

        # Initialize NLP pipeline
        with NLPPipeline(
            model_name=SPACY_MODEL, enable_bert=ENABLE_BERT, enable_chunking=True
        ) as pipeline:
            # Process all text columns at once
            df = pipeline.process_dataframe(
                df, available_columns, include_bert_embeddings=INCLUDE_BERT_EMBEDDINGS
            )

            # Save processed data
            save_csv(df, OUTPUT_CSV_PATH)
            logger.info(f"Successfully saved processed data to {OUTPUT_CSV_PATH}")

            # Log column summary
            new_columns = [col for col in df.columns if col not in TEXT_COLUMNS]
            logger.info(f"Added {len(new_columns)} new columns: {new_columns[:10]}...")
            if INCLUDE_BERT_EMBEDDINGS:
                logger.info("BERT embeddings included in output")

    except FileNotFoundError as e:
        logger.error(f"Input file not found: {e}")
    except Exception as e:
        logger.error(f"Error during NLP processing: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
