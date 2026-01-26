from .base_strategy import BaseStrategy
import pandas as pd
import logging

logger = logging.getLogger(__name__)


class ModeStrategy(BaseStrategy):
    """Fill missing values with the mode (most frequent value)."""

    def fill(self, series: pd.Series) -> pd.Series:
        mode_value = series.mode()
        if not mode_value.empty:
            mode_value = mode_value[0]
            filled = series.fillna(mode_value)
            logger.info(f"Filled '{series.name}' with mode: {mode_value}")
            return filled
        logger.warning(f"No mode found for '{series.name}', returning unchanged")
        return series

    def get_description(self) -> str:
        return "Fill with most frequent value"
