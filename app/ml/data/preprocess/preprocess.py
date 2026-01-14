import logging.config
import tomllib
from utils import RawFolderFilesPath
from app.ml.data.preprocess.pdf_preprocessor import PDFPreprocessor


logger = logging.getLogger(__name__)


def main():
    with open("logging.toml", "rb") as f:
        logging.config.dictConfig(tomllib.load(f))

    raw_folder = RawFolderFilesPath

    for filepath in raw_folder.iterdir():
        if filepath.suffix != ".pdf":
            continue

        try:
            with PDFPreprocessor(str(filepath), filepath.name) as preprocessor:
                details = preprocessor.extract_project_details()

                if details and details.is_valid:
                    preprocessor.write_to_csv(details)
                    logger.info(f"Successfully extracted: {filepath.name}")
                else:
                    preprocessor.write_to_failed_extraction_csv()
                    logger.warning(f"Invalid data extracted from {filepath.name}")

        except Exception as e:
            logger.error(f"Failed to process {filepath.name}: {e}", exc_info=True)


if __name__ == "__main__":
    main()
