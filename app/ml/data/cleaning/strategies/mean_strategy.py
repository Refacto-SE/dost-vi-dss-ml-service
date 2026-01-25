from .base_strategy import BaseStrategy
import pandas as pd
import logging

logger = logging.getLogger(__name__)


class MeanStrategy(BaseStrategy):
    """Fill missing values with the mean."""

    def fill(self, series: pd.Series) -> pd.Series:
        mean_value = series.mean()
        filled = series.fillna(mean_value)
        logger.info(f"Filled '{series.name}' with mean: {mean_value}")
        return filled

    def get_description(self) -> str:
        return "Fill with mean value"
