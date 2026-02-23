"""
Final decision model trainer (meta-model).
Aggregates predictions from all aspect and organizational models.
"""

import json
import logging
import pickle
from pathlib import Path
from typing import Any, Dict, Optional

import numpy as np
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
    roc_auc_score,
)
from sklearn.neural_network import MLPClassifier

logger = logging.getLogger(__name__)


class FinalDecisionModelTrainer:
    """
    Trains the final decision model (meta-model).

    This model takes probability predictions from:
    - 5 aspect models (marketing, technological, financial, management, socio_economic)
    - 1 organizational model

    And produces the final project status prediction.
    """

    def __init__(self, random_state: int = 42):
        """
        Initialize the final decision model trainer.

        Args:
            random_state: Random seed for reproducibility
        """
        self.random_state = random_state

        # Meta-model candidates (prefer simpler models for meta-learning)
        self.classifiers = {
            "LogisticRegression": LogisticRegression(
                max_iter=1000, random_state=random_state, class_weight="balanced"
            ),
            "RandomForest": RandomForestClassifier(
                n_estimators=50,
                max_depth=5,
                random_state=random_state,
                class_weight="balanced",
            ),
            "GradientBoosting": GradientBoostingClassifier(
                n_estimators=50, max_depth=3, random_state=random_state
            ),
            "MLP": MLPClassifier(
                hidden_layer_sizes=(32, 16),
                max_iter=500,
                random_state=random_state,
                early_stopping=True,
                validation_fraction=0.1,
            ),
        }

        self.best_model: Optional[Any] = None
        self.best_model_name: Optional[str] = None
        self.best_score = 0.0
        self.evaluation_results: Dict[str, Any] = {}

        # Expected input: probabilities from 6 models
        self.expected_num_classes: Optional[int] = None

    def prepare_meta_features(
        self, aspect_probas: Dict[str, np.ndarray], org_probas: np.ndarray
    ) -> np.ndarray:
        """
        Prepare meta-features by concatenating all probability predictions.

        Args:
            aspect_probas: Dictionary of aspect name -> probability predictions
            org_probas: Organizational model probability predictions

        Returns:
            Concatenated probability features for meta-model
        """
        # Define expected aspect order
        aspect_order = [
            "marketing",
            "technological",
            "financial",
            "management",
            "socio_economic",
        ]

        # Collect all probability predictions in consistent order
        meta_features_list = []

        for aspect in aspect_order:
            if aspect not in aspect_probas:
                raise ValueError(f"Missing predictions for aspect: {aspect}")
            meta_features_list.append(aspect_probas[aspect])

        # Add organizational probabilities
        meta_features_list.append(org_probas)

        # Concatenate all probabilities
        meta_features = np.hstack(meta_features_list)

        logger.info(f"Meta-features shape: {meta_features.shape}")

        return meta_features

    def train_single_model(
        self,
        model_name: str,
        model: Any,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_test: np.ndarray,
        y_test: np.ndarray,
    ) -> Dict[str, Any]:
        """
        Train and evaluate a single meta-classifier.

        Args:
            model_name: Name of the classifier
            model: Classifier instance
            X_train: Training meta-features (probability predictions)
            y_train: Training labels
            X_test: Test meta-features
            y_test: Test labels

        Returns:
            Dictionary containing evaluation metrics
        """
        logger.info(f"  Training {model_name}...")

        # Train model
        model.fit(X_train, y_train)

        # Make predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)

        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        f1_macro = f1_score(y_test, y_pred, average="macro", zero_division=0)
        f1_weighted = f1_score(y_test, y_pred, average="weighted", zero_division=0)

        # ROC-AUC (for multi-class, use ovr strategy)
        try:
            roc_auc = roc_auc_score(
                y_test, y_pred_proba, multi_class="ovr", average="weighted"
            )
        except Exception:
            roc_auc = None

        # Classification report
        class_report = classification_report(
            y_test, y_pred, output_dict=True, zero_division=0
        )

        metrics = {
            "model_name": model_name,
            "accuracy": float(accuracy),
            "f1_macro": float(f1_macro),
            "f1_weighted": float(f1_weighted),
            "roc_auc": float(roc_auc) if roc_auc is not None else None,
            "classification_report": class_report,
        }

        logger.info(
            f"    Accuracy: {accuracy:.4f}, "
            f"F1-Macro: {f1_macro:.4f}, "
            f"F1-Weighted: {f1_weighted:.4f}"
        )

        return metrics

    def train(
        self,
        X_train_meta: np.ndarray,
        y_train: np.ndarray,
        X_test_meta: np.ndarray,
        y_test: np.ndarray,
    ) -> None:
        """
        Train all candidate meta-classifiers and select the best one.

        Args:
            X_train_meta: Training meta-features (concatenated probabilities)
            y_train: Training labels
            X_test_meta: Test meta-features
            y_test: Test labels
        """
        logger.info("Training final decision model (meta-model)")
        logger.info(
            f"  Train samples: {X_train_meta.shape[0]}, Test samples: {X_test_meta.shape[0]}"
        )
        logger.info(f"  Meta-feature dimension: {X_train_meta.shape[1]}")

        # Store expected number of classes
        self.expected_num_classes = (
            X_train_meta.shape[1] // 6
        )  # 6 models (5 aspects + 1 org)

        results = []

        for model_name, model in self.classifiers.items():
            try:
                metrics = self.train_single_model(
                    model_name, model, X_train_meta, y_train, X_test_meta, y_test
                )
                results.append(metrics)

                # Track best model based on F1-weighted score
                if metrics["f1_weighted"] > self.best_score:
                    self.best_score = metrics["f1_weighted"]
                    self.best_model = model
                    self.best_model_name = model_name

            except Exception as e:
                logger.error(f"  Error training {model_name}: {e}")
                continue

        self.evaluation_results = {
            "model_type": "final_decision",
            "best_model": self.best_model_name,
            "best_f1_weighted": self.best_score,
            "all_models": results,
            "train_samples": int(X_train_meta.shape[0]),
            "test_samples": int(X_test_meta.shape[0]),
            "meta_feature_dimension": int(X_train_meta.shape[1]),
            "num_base_models": 6,
            "num_classes": self.expected_num_classes
            if self.expected_num_classes is not None
            else 0,
        }

        logger.info(
            f"✓ Best meta-model: {self.best_model_name} (F1-Weighted: {self.best_score:.4f})"
        )

    def save_model(self, output_dir: Path) -> None:
        """
        Save the best model and evaluation results.

        Args:
            output_dir: Directory to save model artifacts
        """
        if self.best_model is None:
            raise ValueError("No model trained yet. Call train() first.")

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Save model
        model_path = output_dir / "model.pkl"
        with open(model_path, "wb") as f:
            pickle.dump(self.best_model, f)
        logger.info(f"Saved model to {model_path}")

        # Save config
        config = {
            "model_type": "final_decision",
            "classifier": self.best_model_name,
            "random_state": self.random_state,
            "num_base_models": 6,
            "base_models": [
                "marketing_aspect",
                "technological_aspect",
                "financial_aspect",
                "management_aspect",
                "socio_economic_aspect",
                "organizational",
            ],
        }
        config_path = output_dir / "config.json"
        with open(config_path, "w") as f:
            json.dump(config, f, indent=2)
        logger.info(f"Saved config to {config_path}")

        # Save metrics
        metrics_path = output_dir / "metrics.json"
        with open(metrics_path, "w") as f:
            json.dump(self.evaluation_results, f, indent=2)
        logger.info(f"Saved metrics to {metrics_path}")

        # Save feature schema
        schema = {
            "input_type": "meta_features",
            "description": "Concatenated probability predictions from all base models",
            "feature_structure": [
                {"model": "marketing_aspect", "type": "probabilities"},
                {"model": "technological_aspect", "type": "probabilities"},
                {"model": "financial_aspect", "type": "probabilities"},
                {"model": "management_aspect", "type": "probabilities"},
                {"model": "socio_economic_aspect", "type": "probabilities"},
                {"model": "organizational", "type": "probabilities"},
            ],
            "total_dimension": self.evaluation_results["meta_feature_dimension"],
            "num_classes_per_model": self.expected_num_classes
            if self.expected_num_classes is not None
            else 0,
        }
        schema_path = output_dir / "feature_schema.json"
        with open(schema_path, "w") as f:
            json.dump(schema, f, indent=2)
        logger.info(f"Saved feature schema to {schema_path}")

    def predict_proba(self, X_meta: np.ndarray) -> np.ndarray:
        """
        Get probability predictions from the meta-model.

        Args:
            X_meta: Meta-features (concatenated probabilities from base models)

        Returns:
            Final probability predictions
        """
        if self.best_model is None:
            raise ValueError("No model trained yet. Call train() first.")

        return self.best_model.predict_proba(X_meta)

    def predict(self, X_meta: np.ndarray) -> np.ndarray:
        """
        Get class predictions from the meta-model.

        Args:
            X_meta: Meta-features (concatenated probabilities from base models)

        Returns:
            Predicted class labels
        """
        if self.best_model is None:
            raise ValueError("No model trained yet. Call train() first.")

        return self.best_model.predict(X_meta)
