from .base_strategy import BaseStrategy
import pandas as pd
import logging

logger = logging.getLogger(__name__)


class ForwardFillStrategy(BaseStrategy):
    """Forward fill missing values (propagate last valid observation)."""

    def fill(self, series: pd.Series) -> pd.Series:
        filled = series.ffill()
        logger.info(f"Forward filled '{series.name}'")
        return filled

    def get_description(self) -> str:
        return "Forward fill (propagate last valid observation)"
