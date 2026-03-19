"""Configuration for data cleaning operations."""

from dataclasses import dataclass, field
from typing import Dict, Any
from .strategies.strategies import StrategyType


@dataclass
class ColumnConfig:
    """Configuration for a single column's cleaning strategy."""

    strategy: StrategyType
    value: Any = None  # Used for CONSTANT strategy

    def __post_init__(self):
        """Validate configuration."""
        if self.strategy == StrategyType.CONSTANT and self.value is None:
            raise ValueError("CONSTANT strategy requires a 'value' parameter")


@dataclass
class CleaningConfig:
    """
    Configuration for data cleaning operations.

    Define cleaning strategies per column. This makes it easy to:
    - Add new columns without modifying code
    - Change strategies per column
    - Maintain consistency across the pipeline
    """

    column_strategies: Dict[str, ColumnConfig] = field(default_factory=dict)
    columns_to_drop: list[str] = field(default_factory=list)

    def add_column_strategy(
        self, column_name: str, strategy: StrategyType, value: Any = None
    ) -> None:
        """Add or update a column's cleaning strategy."""
        self.column_strategies[column_name] = ColumnConfig(strategy, value)

    def get_column_strategy(self, column_name: str) -> ColumnConfig | None:
        """Get the strategy for a specific column."""
        return self.column_strategies.get(column_name)


# Default configuration for the project
def get_default_config() -> CleaningConfig:
    """
    Get the default cleaning configuration for this project.

    Modify this function to adjust default strategies without changing
    the core cleaning logic.
    """
    config = CleaningConfig(
        columns_to_drop=[
            "filename",
            "proponent_name",
            "proponent_address",
            "proponent_email",
            "proponent_contact_number",
            "project_title",
        ]
    )

    # Numeric columns: use median (robust to outliers)
    config.add_column_strategy("ifund", StrategyType.MEDIAN)
    config.add_column_strategy("total_project_cost", StrategyType.MEDIAN)
    config.add_column_strategy("proponent_equity", StrategyType.MEDIAN)
    config.add_column_strategy("years_operated", StrategyType.MEDIAN)
    config.add_column_strategy("total_workers", StrategyType.MEDIAN)

    # Categorical columns: use mode
    config.add_column_strategy("profit_status", StrategyType.MODE)
    config.add_column_strategy("organization_type", StrategyType.MODE)
    config.add_column_strategy("enterprise_type", StrategyType.MODE)

    # Text/aspect columns: fill with "not available"
    config.add_column_strategy(
        "marketing_aspect", StrategyType.CONSTANT, value="not available"
    )
    config.add_column_strategy(
        "technological_aspect", StrategyType.CONSTANT, value="not available"
    )
    config.add_column_strategy(
        "financial_aspect", StrategyType.CONSTANT, value="not available"
    )
    config.add_column_strategy(
        "management_aspect", StrategyType.CONSTANT, value="not available"
    )
    config.add_column_strategy(
        "socio_economic_aspect", StrategyType.CONSTANT, value="not available"
    )
    config.add_column_strategy(
        "proponent_name", StrategyType.CONSTANT, value="not available"
    )
    config.add_column_strategy(
        "proponent_email", StrategyType.CONSTANT, value="not available"
    )
    config.add_column_strategy(
        "proponent_address", StrategyType.CONSTANT, value="not available"
    )
    config.add_column_strategy(
        "proponent_contact_number", StrategyType.CONSTANT, value="not available"
    )
    config.add_column_strategy("filename", StrategyType.CONSTANT, value="not available")
    config.add_column_strategy(
        "project_title", StrategyType.CONSTANT, value="not available"
    )

    return config
