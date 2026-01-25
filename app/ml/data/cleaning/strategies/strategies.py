"""Missing value filling strategies for different column types."""

import logging

from .base_strategy import BaseStrategy, StrategyType
from .median_strategy import MedianStrategy
from .mean_strategy import MeanStrategy
from .mode_strategy import ModeStrategy
from .constant_strategy import ConstantStrategy
from .forward_fill_strategy import ForwardFillStrategy
from .backward_fill_strategy import BackwardFillStrategy

logger = logging.getLogger(__name__)


# Strategy factory
def create_strategy(strategy_type: StrategyType, **kwargs) -> BaseStrategy:
    """Factory function to create filling strategies."""
    strategies = {
        StrategyType.MEDIAN: MedianStrategy,
        StrategyType.MEAN: MeanStrategy,
        StrategyType.MODE: ModeStrategy,
        StrategyType.CONSTANT: lambda: ConstantStrategy(kwargs.get("value", 0)),
        StrategyType.FORWARD_FILL: ForwardFillStrategy,
        StrategyType.BACKWARD_FILL: BackwardFillStrategy,
    }

    strategy_class = strategies.get(strategy_type)
    if strategy_class is None:
        raise ValueError(f"Unknown strategy type: {strategy_type}")

    return strategy_class()
