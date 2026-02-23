"""
Organizational model configuration.

Configuration for training the organizational model using numeric features
like profit status, organization type, enterprise type, etc.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class OrganizationalConfig:
    """Configuration for organizational model training."""

    feature_names: List[str] = field(
        default_factory=lambda: [
            "profit_status",
            "organization_type",
            "enterprise_type",
            "years_operated",
            "total_workers",
            "ifund",
            "total_project_cost",
            "proponent_equity",
            "repayment_rate",
        ]
    )

    # Organizational-specific settings
    use_grid_search: bool = True
    enable_feature_scaling: bool = True  # Numeric features need scaling
    handle_missing_values: bool = True
    missing_value_strategy: str = "median"  # "median", "mean", or "mode"


__all__ = ["OrganizationalConfig"]
