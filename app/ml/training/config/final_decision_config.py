"""
Final decision model (meta-model) configuration.

Configuration for training the meta-model that aggregates predictions from
all aspect models and the organizational model.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class FinalDecisionConfig:
    """Configuration for final decision model (meta-model) training."""

    num_base_models: int = 7  # 5 aspects + 1 environmental + 1 organizational
    expected_aspects: List[str] = field(
        default_factory=lambda: [
            "marketing",
            "technological",
            "financial",
            "management",
            "socio_economic",
            "environmental",
        ]
    )

    # Meta-model specific settings
    use_grid_search: bool = True
    meta_model_types: List[str] = field(
        default_factory=lambda: [
            "LogisticRegression",
            "RandomForest",
            "GradientBoosting",
            "MLP",
        ]
    )

    def validate_meta_features(self, num_features: int, num_classes: int) -> bool:
        """
        Validate that meta-features have expected dimensions.

        Args:
            num_features: Number of meta-features
            num_classes: Number of target classes

        Returns:
            True if valid, False otherwise
        """
        expected_features = self.num_base_models * num_classes
        return num_features == expected_features


__all__ = ["FinalDecisionConfig"]
