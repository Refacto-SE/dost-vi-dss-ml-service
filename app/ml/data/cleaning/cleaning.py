import pandas as pd
import logging.config
from utils import RAWDATACSV
from pathlib import Path


logger = logging.getLogger(__name__)


class DataCleaning:
    """Handles data cleaning operations for CSV datasets."""

    def __init__(self, csv_path: Path):
        """Initialize with CSV file path and load data."""
        self.csv_path = csv_path
        self.df: pd.DataFrame | None = None
        self._load_data()

    def _load_data(self) -> None:
        """Load CSV data into DataFrame."""
        try:
            self.df = pd.read_csv(self.csv_path)
            logger.info(f"Loaded data from {self.csv_path}")
        except FileNotFoundError:
            logger.error(f"File not found: {self.csv_path}")
            raise
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise

    def get_missing_values_summary(self) -> pd.DataFrame:
        """Get summary of missing values per column."""
        if self.df is None:
            raise ValueError("DataFrame not loaded")

        missing = self.df.isna().sum()
        missing_pct = (missing / len(self.df)) * 100

        summary = pd.DataFrame(
            {"Missing_Count": missing, "Missing_Percentage": missing_pct}
        )
        summary = summary[summary["Missing_Count"] > 0].sort_values(
            "Missing_Count", ascending=False
        )

        logger.info(f"\nMissing Values Summary:\n{summary}")
        return summary

    def drop_rows_with_any_missing(self) -> pd.DataFrame:
        """Drop any row that has at least one missing value."""
        if self.df is None:
            raise ValueError("DataFrame not loaded")

        initial_rows = len(self.df)
        self.df = self.df.dropna(axis=0, how="any")
        removed = initial_rows - len(self.df)
        logger.info(
            f"Dropped {removed} rows with any missing values. Rows: {initial_rows} -> {len(self.df)}"
        )
        return self.df

    def fill_missing_values(self): ...

    def remove_duplicates(self) -> pd.DataFrame:
        """Remove duplicate rows."""
        if self.df is None:
            raise ValueError("DataFrame not loaded")
        initial_count = len(self.df)
        self.df = self.df.drop_duplicates()
        removed = initial_count - len(self.df)
        logger.info(f"Removed {removed} duplicate rows")
        return self.df

    def get_data_info(self) -> None:
        """Print DataFrame info and statistics."""
        if self.df is None:
            raise ValueError("DataFrame not loaded")
        logger.info("\nDataFrame Info:")
        self.df.info()
        logger.info("\nDataFrame Description:")
        logger.info(f"\n{self.df.describe()}")

    def save_cleaned_data(self, output_path: Path = Path("/")) -> None:
        """Save cleaned data to CSV."""
        if self.df is None:
            raise ValueError("DataFrame not loaded")
        if output_path is None:
            output_path = self.csv_path.parent / f"{self.csv_path.stem}_cleaned.csv"

        self.df.to_csv(output_path, index=False)
        logger.info(f"Cleaned data saved to {output_path}")


def main():
    try:
        # Initialize cleaner with data
        cleaner = DataCleaning(csv_path=RAWDATACSV)

        # Get data info
        cleaner.get_data_info()

        # Check missing values
        missing_summary = cleaner.get_missing_values_summary()
        print(missing_summary)
        # Clean data
        cleaner.remove_duplicates()
        # cleaner.fill_missing_values()
        cleaner.drop_rows_with_any_missing()
        missing_summary = cleaner.get_missing_values_summary()

        # Save cleaned data
        # cleaner.save_cleaned_data()

    except Exception as e:
        logger.error(f"Error in main: {e}")
        raise


if __name__ == "__main__":
    main()
