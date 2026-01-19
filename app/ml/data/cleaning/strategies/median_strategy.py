from .base_strategy import BaseStrategy
import pandas as pd
import logging

logger = logging.getLogger(__name__)


class MedianStrategy(BaseStrategy):
    """Fill missing values with the median (robust to outliers)."""

    def fill(self, series: pd.Series) -> pd.Series:
        median_value = series.median()
        filled = series.fillna(median_value)
        logger.info(f"Filled '{series.name}' with median: {median_value}")
        return filled

    def get_description(self) -> str:
        return "Fill with median value"
