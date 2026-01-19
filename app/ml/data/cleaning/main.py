from .data_cleaning import DataCleaning
from .utils import RAWDATACSV
import logging.config
import tomllib

logger = logging.getLogger(__name__)


def main():
    with open("logging.toml", "rb") as f:
        logging.config.dictConfig(tomllib.load(f))

    with DataCleaning(RAWDATACSV) as cleaner:
        cleaned_df = cleaner.clean()

        if cleaned_df is not None:
            cleaner.save()
            logger.info("Cleaning successful")
        else:
            logger.warning("Cleaning failed")


if __name__ == "__main__":
    main()
