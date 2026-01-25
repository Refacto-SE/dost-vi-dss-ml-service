from .base_strategy import BaseStrategy
import pandas as pd
import logging

logger = logging.getLogger(__name__)


class BackwardFillStrategy(BaseStrategy):
    """Backward fill missing values (propagate next valid observation)."""

    def fill(self, series: pd.Series) -> pd.Series:
        filled = series.bfill()
        logger.info(f"Backward filled '{series.name}'")
        return filled

    def get_description(self) -> str:
        return "Backward fill (propagate next valid observation)"
