import logging.config
import tomllib
from .utils import RawFolderFilesPath
from .document_preprocessor import DocumentPreprocessor
from pathlib import Path

logger = logging.getLogger(__name__)


def main():
    config_path = Path(__file__).with_name("logging.toml")
    if config_path.is_file():
        with config_path.open("rb") as f:
            logging.config.dictConfig(tomllib.load(f))
    else:
        logging.basicConfig(level=logging.INFO)

    raw_folder = RawFolderFilesPath

    for filepath in raw_folder.iterdir():
        if filepath.suffix not in {".pdf", ".docx", ".doc"}:
            continue
        try:
            with DocumentPreprocessor(str(filepath), filepath.name) as preprocessor:
                details = preprocessor.extract_project_details()

                if details and details.is_valid:
                    preprocessor.write_to_csv(details)
                    logger.info(f"Successfully extracted: {filepath.name}")
                else:
                    validation_errors = (
                        details.getErrors() if details else ["No data extracted"]
                    )
                    preprocessor.write_to_failed_extraction_csv(validation_errors)
                    logger.warning(
                        f"Invalid data extracted from {filepath.name}. "
                        f"Errors: {', '.join(validation_errors)}"
                    )

        except Exception as e:
            logger.error(f"Failed to process {filepath.name}: {e}", exc_info=True)


if __name__ == "__main__":
    main()
