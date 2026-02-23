"""
Organizational model trainer.
Trains classifiers using numeric organizational features.
"""

import logging
from pathlib import Path
from typing import List, Optional

import numpy as np

from app.ml.training.base_model_trainer import BaseModelTrainer, ModelConfig

logger = logging.getLogger(__name__)


class OrganizationalConfig:
    """Configuration for organizational model training."""

    def __init__(self, feature_names: Optional[List[str]] = None):
        """
        Initialize organizational configuration.

        Args:
            feature_names: List of organizational feature names
        """
        self.feature_names = feature_names or [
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


class OrganizationalModelTrainer:
    """
    Trains and evaluates organizational classification model.

    Uses numeric organizational features to predict project status.
    Uses dependency injection for base trainer and configuration.
    """

    def __init__(
        self,
        base_trainer: Optional[BaseModelTrainer] = None,
        config: Optional[OrganizationalConfig] = None,
        random_state: int = 42,
    ):
        """
        Initialize the organizational model trainer.

        Args:
            base_trainer: Base trainer instance (creates new if None)
            config: Organizational configuration (creates new if None)
            random_state: Random seed for reproducibility
        """
        self.random_state = random_state

        # Dependency injection - create defaults if not provided
        self.config = config or OrganizationalConfig()

        # Initialize base trainer with model config
        model_config = ModelConfig(random_state=random_state)
        self.base_trainer = base_trainer or BaseModelTrainer(config=model_config)

        # Expose commonly used attributes from base trainer
        self.best_model = None
        self.best_model_name: Optional[str] = None
        self.best_score = 0.0
        self.evaluation_results: dict = {}

    def train(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_test: np.ndarray,
        y_test: np.ndarray,
    ) -> None:
        """
        Train all candidate classifiers and select the best one.

        Args:
            X_train: Training features (organizational numeric features)
            y_train: Training labels
            X_test: Test features
            y_test: Test labels
        """
        # Delegate to base trainer
        self.base_trainer.train_all_models(
            X_train, y_train, X_test, y_test, model_type="organizational"
        )

        # Sync state from base trainer
        self._sync_from_base_trainer()

        logger.info(
            f"✓ Best model: {self.best_model_name} (F1-Weighted: {self.best_score:.4f})"
        )

    def _sync_from_base_trainer(self) -> None:
        """Synchronize state from base trainer to this trainer."""
        self.best_model = self.base_trainer.best_model
        self.best_model_name = self.base_trainer.best_model_name
        self.best_score = self.base_trainer.best_score
        self.evaluation_results = self.base_trainer.evaluation_results.copy()

    def save_model(self, output_dir: Path) -> None:
        """
        Save the best model and evaluation results.

        Args:
            output_dir: Directory to save model artifacts
        """
        # Prepare organizational-specific config
        model_config = {
            "model_type": "organizational",
        }

        # Prepare feature schema
        feature_schema = {
            "input_type": "organizational_features",
            "feature_dimension": self.evaluation_results.get("feature_dimension"),
            "feature_names": self.config.feature_names,
        }

        # Delegate to base trainer
        self.base_trainer.save_model(
            output_dir=Path(output_dir),
            model_config=model_config,
            feature_schema=feature_schema,
        )

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Get probability predictions from the best model.

        Args:
            X: Input features (organizational features)

        Returns:
            Probability predictions for each class
        """
        return self.base_trainer.predict_proba(X)

    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Get class predictions from the best model.

        Args:
            X: Input features (organizational features)

        Returns:
            Predicted class labels
        """
        return self.base_trainer.predict(X)
