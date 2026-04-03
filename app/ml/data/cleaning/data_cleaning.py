import pandas as pd
import logging
from pathlib import Path
from typing import Optional
from .config import CleaningConfig, get_default_config
from .strategies.strategies import create_strategy
from app.core.config import settings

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

            self._drop_columns()
            logger.info("Non-feature columns dropped")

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

        if output_path is None:
            csv_dir = settings.csv_dir
            csv_dir.mkdir(parents=True, exist_ok=True)
            output_path = csv_dir / f"{self.csv_path.stem}_cleaned.csv"

        self.df.to_csv(output_path, index=False)
        logger.info(f"Cleaned data saved to {output_path}")

    # ---------- Internal pipeline steps ----------

    def _load_data(self) -> None:
        self.df = pd.read_csv(self.csv_path)
        logger.info(f"Loaded CSV with shape {self.df.shape}")

    def _drop_columns(self) -> None:
        if self.df is None:
            raise ValueError("Dataframe has not been initialized")
        cols_to_drop = [c for c in self.config.columns_to_drop if c in self.df.columns]
        if cols_to_drop:
            self.df = self.df.drop(columns=cols_to_drop)
            logger.info(f"Dropped columns: {cols_to_drop}")

    def _fill_missing_values(self) -> None:
        if self.df is None:
            raise ValueError("Dataframe has not been initialized")
        total_missing = self.df.isna().sum().sum()
        if total_missing == 0:
            return

        self._fill_status_of_refund()
        self._fill_refund_rate()

        for column, cfg in self.config.column_strategies.items():
            if column not in self.df.columns:
                continue
            if not self.df[column].isna().any():
                continue

            strategy = create_strategy(cfg.strategy, value=cfg.value)
            self.df[column] = strategy.fill(self.df[column])

        remaining = self.df.isna().sum().sum()
        logger.info(f"Missing values filled: {total_missing - remaining}")

    def _fill_status_of_refund(self) -> None:
        """Fill missing values for the status_of_refund column if configured."""
        if self.df is None:
            raise ValueError("Dataframe has not been initialized")
        status_column = self.config.status_of_refund_column
        if status_column not in self.df.columns:
            return

        status_config = self.config.column_strategies.get(status_column)
        if status_config is None:
            return
        if not self.df[status_column].isna().any():
            return

        strategy = create_strategy(status_config.strategy, value=status_config.value)
        self.df[status_column] = strategy.fill(self.df[status_column])

    def _fill_refund_rate(self) -> None:
        """Fill rate_of_refund using status_of_refund-aware defaults."""
        if self.df is None:
            raise ValueError("Dataframe has not been initialized")
        rate_column = self.config.rate_of_refund_column
        status_column = self.config.status_of_refund_column
        if rate_column not in self.df.columns:
            return
        if status_column not in self.df.columns:
            return
        if not self.df[rate_column].isna().any():
            return

        ongoing_status_value = self.config.ongoing_refund_status_value
        ongoing_fill_value = self.config.refund_rate_ongoing_value
        ongoing_mask = self.df[status_column] == ongoing_status_value
        ongoing_missing = ongoing_mask & self.df[rate_column].isna()
        if ongoing_missing.any():
            self.df.loc[ongoing_missing, rate_column] = ongoing_fill_value

        remaining_missing = self.df[rate_column].isna()
        if remaining_missing.any():
            rate_config = self.config.column_strategies.get(rate_column)
            if rate_config is None:
                return
            strategy = create_strategy(rate_config.strategy, value=rate_config.value)
            filled_series = strategy.fill(self.df[rate_column])
            self.df.loc[remaining_missing, rate_column] = filled_series.loc[
                remaining_missing
            ]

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

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        return False
