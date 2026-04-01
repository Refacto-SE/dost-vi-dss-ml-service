"""
Target variable configuration.

Defines which target variable the training pipeline should use.
Only one target variable can be active at a time.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List


class TargetVariable(str, Enum):
    """Supported target variables for training."""

    STATUS = "status_of_rate_of_refund"
    rate_of_refund = "rate_of_refund_class"


@dataclass
class TargetConfig:
    """Configuration for the active target variable.

    Only one target variable should be used per training run.
    Set `target` to choose between project status classification
    and rate_of_refund performance classification.

    Attributes:
        target: The active target variable
        status_column: Column name for project status labels
        rate_of_refund_column: Column name for rate_of_refund rate values
        rate_of_refund_low_threshold: Rates below this are classified as 'low'
        rate_of_refund_medium_threshold: Rates below this (but above low) are 'medium'
        rate_of_refund_class_labels: Ordered class labels for rate_of_refund classification
    """

    target: TargetVariable = TargetVariable.rate_of_refund

    # Status target settings
    status_column: str = "status_of_refund"

    # rate_of_refund target settings
    rate_of_refund_column: str = "rate_of_refund"
    rate_of_refund_low_threshold: float = 60.0
    rate_of_refund_medium_threshold: float = 95.0
    rate_of_refund_class_labels: List[str] = field(
        default_factory=lambda: ["low", "medium", "high"]
    )

    @property
    def is_status_target(self) -> bool:
        """Check if the active target is project status."""
        return self.target == TargetVariable.STATUS

    @property
    def is_rate_of_refund_target(self) -> bool:
        """Check if the active target is rate_of_refund classification."""
        return self.target == TargetVariable.rate_of_refund

    @property
    def label_column(self) -> str:
        """Get the column name used for dropping NaN rows during loading."""
        if self.is_status_target:
            return self.status_column
        return self.rate_of_refund_column

    def classify_rate_of_refund(self, rate: float) -> str:
        """Classify a rate_of_refund rate into a category.

        Args:
            rate: rate_of_refund rate percentage (0-100)

        Returns:
            Classification label: 'low', 'medium', or 'high'
        """
        if rate < self.rate_of_refund_low_threshold:
            return "low"
        elif rate < self.rate_of_refund_medium_threshold:
            return "medium"
        else:
            return "high"

    def classify_score(self, score: float) -> str:
        """Map a 0–100 ML success score to a title-case classification label.

        Uses the same thresholds as ``classify_rate_of_refund`` so that the
        section-level labels stay consistent with the training configuration.

        Args:
            score: Numeric success score in [0, 100].

        Returns:
            One of ``"Low"``, ``"Medium"``, or ``"High"``.
        """
        if score < self.rate_of_refund_low_threshold:
            return "Low"
        elif score < self.rate_of_refund_medium_threshold:
            return "Medium"
        else:
            return "High"


__all__ = ["TargetVariable", "TargetConfig"]
