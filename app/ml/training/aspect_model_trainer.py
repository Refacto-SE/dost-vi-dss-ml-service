"""
Aspect-specific model trainer.
Trains individual classifiers for each aspect using BERT embeddings.
"""

import logging
from pathlib import Path
from typing import Optional

import numpy as np

from app.ml.training.base_model_trainer import BaseModelTrainer, ModelConfig

logger = logging.getLogger(__name__)


class AspectConfig:
    """Configuration for aspect-specific model training."""

    def __init__(self, aspect_name: str, embedding_dimension: Optional[int] = None):
        """
        Initialize aspect configuration.

        Args:
            aspect_name: Name of the aspect (e.g., 'marketing', 'technological')
            embedding_dimension: Expected BERT embedding dimension
        """
        self.aspect_name = aspect_name
        self.embedding_dimension = embedding_dimension


class AspectModelTrainer:
    """
    Trains and evaluates aspect-specific classification models.

    Each aspect model is trained independently using its BERT embeddings.
    Uses dependency injection for base trainer and configuration.
    """

    def __init__(
        self,
        aspect_name: str,
        base_trainer: Optional[BaseModelTrainer] = None,
        config: Optional[AspectConfig] = None,
        random_state: int = 42,
    ):
        """
        Initialize the aspect model trainer.

        Args:
            aspect_name: Name of the aspect (e.g., 'marketing', 'technological')
            base_trainer: Base trainer instance (creates new if None)
            config: Aspect configuration (creates new if None)
            random_state: Random seed for reproducibility
        """
        self.aspect_name = aspect_name
        self.random_state = random_state

        # Dependency injection - create defaults if not provided
        self.config = config or AspectConfig(aspect_name=aspect_name)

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
            X_train: Training features (BERT embeddings)
            y_train: Training labels
            X_test: Test features
            y_test: Test labels
        """
        # Update config with actual embedding dimension
        self.config.embedding_dimension = X_train.shape[1]

        # Delegate to base trainer
        self.base_trainer.train_all_models(
            X_train, y_train, X_test, y_test, model_type=f"{self.aspect_name}_aspect"
        )

        # Sync state from base trainer
        self._sync_from_base_trainer()

        # Update evaluation results with aspect-specific info
        self.evaluation_results["aspect"] = self.aspect_name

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
        # Prepare aspect-specific config
        model_config = {
            "aspect": self.aspect_name,
            "model_type": "aspect_classifier",
        }

        # Prepare feature schema
        feature_schema = {
            "input_type": "bert_embeddings",
            "aspect": self.aspect_name,
            "embedding_dimension": self.config.embedding_dimension
            or self.evaluation_results.get("feature_dimension"),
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
            X: Input features (BERT embeddings)

        Returns:
            Probability predictions for each class
        """
        return self.base_trainer.predict_proba(X)

    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Get class predictions from the best model.

        Args:
            X: Input features (BERT embeddings)

        Returns:
            Predicted class labels
        """
        return self.base_trainer.predict(X)
