"""Main entry point for NLP Pipeline processing."""

import logging.config
import tomllib
from pathlib import Path

from .nlp_pipeline import NLPPipeline
from .utils import load_csv, save_csv
from .config import INPUT_CSV_PATH, OUTPUT_CSV_PATH, TEXT_COLUMNS, SPACY_MODEL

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

        # Initialize NLP pipeline
        with NLPPipeline(model_name=SPACY_MODEL) as pipeline:
            # Process each text column
            for text_column in TEXT_COLUMNS:
                if text_column not in df.columns:
                    logger.warning(
                        f"Column '{text_column}' not found in data, skipping"
                    )
                    continue

                logger.info(f"Processing column: {text_column}")
                df = pipeline.process_dataframe(df, text_column)

            # Save processed data
            save_csv(df, OUTPUT_CSV_PATH)
            logger.info(f"Successfully saved processed data to {OUTPUT_CSV_PATH}")

    except FileNotFoundError as e:
        logger.error(f"Input file not found: {e}")
    except Exception as e:
        logger.error(f"Error during NLP processing: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
