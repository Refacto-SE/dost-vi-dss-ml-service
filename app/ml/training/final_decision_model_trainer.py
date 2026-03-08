"""
Final decision model trainer (meta-model).

Aggregates predictions from all aspect and organizational models.
Delegates training, evaluation, and persistence to BaseModelTrainer.
"""

import logging
from pathlib import Path
from typing import Dict, Optional

import numpy as np
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier

from app.ml.training.base_model_trainer import BaseModelTrainer
from app.ml.training.config import FinalDecisionConfig, ModelConfig

logger = logging.getLogger(__name__)


class FinalDecisionModelTrainer:
    """Trains the final decision model (meta-model).

    This model takes probability predictions from:
    - 5 aspect models (marketing, technological, financial, management, socio_economic)
    - 1 organizational model

    And produces the final project outcome prediction.
    """

    def __init__(
        self,
        config: Optional[FinalDecisionConfig] = None,
        model_config: Optional[ModelConfig] = None,
    ):
        """Initialize the final decision model trainer.

        Args:
            config: Final decision model configuration (creates new if None)
            model_config: Model configuration for training settings
        """
        self.model_config = model_config or ModelConfig()
        self.config = config or FinalDecisionConfig()

        # Initialize base trainer with meta-model specific classifiers
        self.base_trainer = BaseModelTrainer(config=self.model_config)
        self.base_trainer.classifiers = self._initialize_meta_classifiers()

        # Expose commonly used attributes from base trainer
        self.best_model = None
        self.best_model_name: Optional[str] = None
        self.best_score = 0.0
        self.evaluation_results: dict = {}

        # Expected input: probabilities from base models
        self.expected_num_classes: Optional[int] = None

    def _initialize_meta_classifiers(self) -> dict:
        """Initialize meta-model specific classifiers.

        Uses simpler models suited for meta-learning on probability features.

        Returns:
            Dictionary of classifier name -> classifier instance
        """
        return {
            "LogisticRegression": LogisticRegression(
                max_iter=1000,
                random_state=self.model_config.random_state,
                class_weight="balanced",
            ),
            "RandomForest": RandomForestClassifier(
                n_estimators=50,
                max_depth=5,
                random_state=self.model_config.random_state,
                class_weight="balanced",
            ),
            "GradientBoosting": GradientBoostingClassifier(
                n_estimators=50,
                max_depth=3,
                random_state=self.model_config.random_state,
            ),
            "MLP": MLPClassifier(
                hidden_layer_sizes=(32, 16),
                max_iter=500,
                random_state=self.model_config.random_state,
                early_stopping=True,
                validation_fraction=0.1,
            ),
        }

    def prepare_meta_features(
        self, aspect_probas: Dict[str, np.ndarray], org_probas: np.ndarray
    ) -> np.ndarray:
        """Prepare meta-features by concatenating all probability predictions.

        Args:
            aspect_probas: Dictionary of aspect name -> probability predictions
            org_probas: Organizational model probability predictions

        Returns:
            Concatenated probability features for meta-model
        """
        meta_features_list = []

        for aspect in self.config.expected_aspects:
            if aspect not in aspect_probas:
                raise ValueError(f"Missing predictions for aspect: {aspect}")
            meta_features_list.append(aspect_probas[aspect])

        # Add organizational probabilities
        meta_features_list.append(org_probas)

        meta_features = np.hstack(meta_features_list)
        logger.info(f"Meta-features shape: {meta_features.shape}")

        return meta_features

    def train(
        self,
        X_train_meta: np.ndarray,
        y_train: np.ndarray,
        X_test_meta: np.ndarray,
        y_test: np.ndarray,
    ) -> None:
        """Train all candidate meta-classifiers and select the best one.

        Args:
            X_train_meta: Training meta-features (concatenated probabilities)
            y_train: Training labels
            X_test_meta: Test meta-features
            y_test: Test labels
        """
        self.expected_num_classes = X_train_meta.shape[1] // self.config.num_base_models

        self.base_trainer.train_all_models(
            X_train_meta, y_train, X_test_meta, y_test, model_type="final_decision"
        )

        self._sync_from_base_trainer()

        # Add meta-model specific info to evaluation results
        self.evaluation_results["meta_feature_dimension"] = int(X_train_meta.shape[1])
        self.evaluation_results["num_base_models"] = self.config.num_base_models
        self.evaluation_results["num_classes"] = (
            self.expected_num_classes if self.expected_num_classes is not None else 0
        )

        logger.info(
            f"✓ Best meta-model: {self.best_model_name} "
            f"(F1-Weighted: {self.best_score:.4f})"
        )

    def _sync_from_base_trainer(self) -> None:
        """Synchronize state from base trainer to this trainer."""
        self.best_model = self.base_trainer.best_model
        self.best_model_name = self.base_trainer.best_model_name
        self.best_score = self.base_trainer.best_score
        self.evaluation_results = self.base_trainer.evaluation_results.copy()

    def save_model(self, output_dir: Path) -> None:
        """Save the best model and evaluation results.

        Args:
            output_dir: Directory to save model artifacts
        """
        base_model_names = [
            f"{aspect}_aspect" for aspect in self.config.expected_aspects
        ] + ["organizational"]

        model_config = {
            "model_type": "final_decision",
            "num_base_models": self.config.num_base_models,
            "base_models": base_model_names,
        }

        feature_schema = {
            "input_type": "meta_features",
            "description": (
                "Concatenated probability predictions from all base models"
            ),
            "feature_structure": [
                {"model": name, "type": "probabilities"} for name in base_model_names
            ],
            "total_dimension": self.evaluation_results.get("meta_feature_dimension", 0),
            "num_classes_per_model": (
                self.expected_num_classes
                if self.expected_num_classes is not None
                else 0
            ),
        }

        self.base_trainer.save_model(
            output_dir=Path(output_dir),
            model_config=model_config,
            feature_schema=feature_schema,
        )

    def predict_proba(self, X_meta: np.ndarray) -> np.ndarray:
        """Get probability predictions from the meta-model.

        Args:
            X_meta: Meta-features (concatenated probabilities from base models)

        Returns:
            Final probability predictions
        """
        return self.base_trainer.predict_proba(X_meta)

    def predict(self, X_meta: np.ndarray) -> np.ndarray:
        """Get class predictions from the meta-model.

        Args:
            X_meta: Meta-features (concatenated probabilities from base models)

        Returns:
            Predicted class labels
        """
        return self.base_trainer.predict(X_meta)
