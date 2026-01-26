from .data_cleaning import DataCleaning
from .utils import RAWDATACSV
import logging.config
import tomllib
from pathlib import Path

logger = logging.getLogger(__name__)


def main():
    config_path = Path(__file__).with_name("logging.toml")
    if config_path.is_file():
        with config_path.open("rb") as f:
            logging.config.dictConfig(tomllib.load(f))
    else:
        logging.basicConfig(level=logging.INFO)

    with DataCleaning(RAWDATACSV) as cleaner:
        cleaned_df = cleaner.clean()

        if cleaned_df is not None:
            cleaner.save()
            logger.info("Cleaning successful")
        else:
            logger.warning("Cleaning failed")


if __name__ == "__main__":
    main()
