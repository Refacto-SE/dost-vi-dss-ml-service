from .base_strategy import BaseStrategy
import pandas as pd
import logging

logger = logging.getLogger(__name__)


class ConstantStrategy(BaseStrategy):
    """Fill missing values with a constant value."""

    def __init__(self, value):
        self.value = value

    def fill(self, series: pd.Series) -> pd.Series:
        missing_count = series.isna().sum()
        filled = series.fillna(self.value)
        logger.info(
            f"Filled {missing_count} missing values in '{series.name}' with '{self.value}'"
        )
        return filled

    def get_description(self) -> str:
        return f"Fill with constant value: {self.value}"
