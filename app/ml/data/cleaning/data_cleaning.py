import pandas as pd
import logging
from pathlib import Path
from typing import Optional
from .config import CleaningConfig, get_default_config
from .strategies.strategies import create_strategy

logger = logging.getLogger(__name__)


class DataCleaning:
    """Main preprocessor for CSV datasets."""

    def __init__(self, csv_path: Path, config: CleaningConfig | None = None):
        self.csv_path = csv_path
        self.config = config or get_default_config()
        self.df: Optional[pd.DataFrame] = None

    def clean(self) -> Optional[pd.DataFrame]:
        """Run the full data-cleaning pipeline."""

        logger.info(f"Starting data cleaning: {self.csv_path.name}")

        try:
            self._load_data()
            logger.info("Data loaded successfully")

            self._drop_rows_with_empty_choices()
            logger.info("Empty choices dropped")

            self._fill_missing_values()
            logger.info("Missing values filled")

            self._remove_duplicates()
            logger.info("Duplicates removed")

            self._drop_rows_with_any_missing()
            logger.info("Rows with missing values dropped")

            if self.df is not None:
                logger.info(
                    f"Cleaning completed successfully. Final shape: {self.df.shape}"
                )
            return self.df

        except Exception as e:
            logger.error(
                f"Data cleaning failed for {self.csv_path.name}: {e}",
                exc_info=True,
            )
            return None

    def save(self, output_path: Path | None = None) -> None:
        """Save cleaned data to CSV."""
        if self.df is None:
            logger.warning("No cleaned data to save")
            return

        output_path = (
            output_path or self.csv_path.parent / f"{self.csv_path.stem}_cleaned.csv"
        )

        self.df.to_csv(output_path, index=False)
        logger.info(f"Cleaned data saved to {output_path}")

    # ---------- Internal pipeline steps ----------

    def _load_data(self) -> None:
        self.df = pd.read_csv(self.csv_path)
        logger.info(f"Loaded CSV with shape {self.df.shape}")

    def _drop_rows_with_empty_choices(self) -> None:
        if self.df is None:
            raise ValueError("Dataframe has not been initialized")

        if "choices" not in self.df.columns:
            return

        initial = len(self.df)
        self.df = self.df[~self.df["choices"].apply(self._is_empty_list)].reset_index(
            drop=True
        )

        dropped = initial - len(self.df)
        if dropped:
            logger.info(f"Dropped {dropped} rows with empty choices")

    def _fill_missing_values(self) -> None:
        if self.df is None:
            raise ValueError("Dataframe has not been initialized")
        total_missing = self.df.isna().sum().sum()
        if total_missing == 0:
            return

        for column, cfg in self.config.column_strategies.items():
            if column not in self.df or column == "choices":
                continue

            if not self.df[column].isna().any():
                continue

            strategy = create_strategy(cfg.strategy, value=cfg.value)
            self.df[column] = strategy.fill(self.df[column])

        remaining = self.df.isna().sum().sum()
        logger.info(f"Missing values filled: {total_missing - remaining}")

    def _remove_duplicates(self) -> None:
        if self.df is None:
            raise ValueError("Dataframe has not been initialized")
        initial = len(self.df)
        self.df = self.df.drop_duplicates()
        removed = initial - len(self.df)

        if removed:
            logger.info(f"Removed {removed} duplicate rows")

    def _drop_rows_with_any_missing(self) -> None:
        if self.df is None:
            raise ValueError("Dataframe has not been initialized")
        initial = len(self.df)
        self.df = self.df.dropna()
        removed = initial - len(self.df)

        if removed:
            logger.info(f"Dropped {removed} rows with remaining missing values")

    # ---------- Helpers ----------

    @staticmethod
    def _is_empty_list(x) -> bool:
        if x == "[]":
            return True
        return isinstance(x, list) and len(x) == 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        return False
