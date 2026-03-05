"""
Base model configuration.

Contains general settings for model training including cross-validation,
scoring metrics, and resource allocation.

Note: ``scoring`` is used by GridSearchCV for hyperparameter tuning and is
intentionally aligned with the model-selection criterion (F1-weighted) used
in ``BaseModelTrainer.train_all_models``.
"""

from dataclasses import dataclass


@dataclass
class ModelConfig:
    """Base configuration for model training."""

    random_state: int = 42
    test_size: float = 0.2
    cv_folds: int = 5
    scoring: str = "f1_weighted"
    n_jobs: int = -1  # Use all available cores
    verbose: int = 1


__all__ = ["ModelConfig"]
