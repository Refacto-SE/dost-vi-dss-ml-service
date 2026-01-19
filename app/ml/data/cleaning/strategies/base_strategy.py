from abc import ABC, abstractmethod
from enum import Enum
import pandas as pd


class StrategyType(Enum):
    """Enumeration of available filling strategies."""

    MEDIAN = "median"
    MEAN = "mean"
    MODE = "mode"
    CONSTANT = "constant"
    FORWARD_FILL = "ffill"
    BACKWARD_FILL = "bfill"
    DROP = "drop"


class BaseStrategy(ABC):
    """Abstract base class for missing value filling strategies."""

    @abstractmethod
    def fill(self, series: pd.Series) -> pd.Series:
        """Fill missing values in a pandas Series."""
        pass

    @abstractmethod
    def get_description(self) -> str:
        """Get a description of the strategy."""
        pass
