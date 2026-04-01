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

    STATUS = "status_of_repayment"
    REPAYMENT = "repayment_class"


@dataclass
class TargetConfig:
    """Configuration for the active target variable.

    Only one target variable should be used per training run.
    Set `target` to choose between project status classification
    and repayment performance classification.

    Attributes:
        target: The active target variable
        status_column: Column name for project status labels
        repayment_column: Column name for repayment rate values
        repayment_low_threshold: Rates below this are classified as 'low'
        repayment_medium_threshold: Rates below this (but above low) are 'medium'
        repayment_class_labels: Ordered class labels for repayment classification
    """

    target: TargetVariable = TargetVariable.REPAYMENT

    # Status target settings
    status_column: str = "status_of_refund"

    # Repayment target settings
    repayment_column: str = "rate_of_refund"
    repayment_low_threshold: float = 60.0
    repayment_medium_threshold: float = 95.0
    repayment_class_labels: List[str] = field(
        default_factory=lambda: ["low", "medium", "high"]
    )

    @property
    def is_status_target(self) -> bool:
        """Check if the active target is project status."""
        return self.target == TargetVariable.STATUS

    @property
    def is_repayment_target(self) -> bool:
        """Check if the active target is repayment classification."""
        return self.target == TargetVariable.REPAYMENT

    @property
    def label_column(self) -> str:
        """Get the column name used for dropping NaN rows during loading."""
        if self.is_status_target:
            return self.status_column
        return self.repayment_column

    def classify_repayment(self, rate: float) -> str:
        """Classify a repayment rate into a category.

        Args:
            rate: Repayment rate percentage (0-100)

        Returns:
            Classification label: 'low', 'medium', or 'high'
        """
        if rate < self.repayment_low_threshold:
            return "low"
        elif rate < self.repayment_medium_threshold:
            return "medium"
        else:
            return "high"

    def classify_score(self, score: float) -> str:
        """Map a 0–100 ML success score to a title-case classification label.

        Uses the same thresholds as ``classify_repayment`` so that the
        section-level labels stay consistent with the training configuration.

        Args:
            score: Numeric success score in [0, 100].

        Returns:
            One of ``"Low"``, ``"Medium"``, or ``"High"``.
        """
        if score < self.repayment_low_threshold:
            return "Low"
        elif score < self.repayment_medium_threshold:
            return "Medium"
        else:
            return "High"


__all__ = ["TargetVariable", "TargetConfig"]
