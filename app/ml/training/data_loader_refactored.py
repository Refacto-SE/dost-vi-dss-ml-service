"""
Simplified data loader module for hierarchical ML pipeline.
Handles data loading and train-test splitting.
Feature engineering is now delegated to app/ml/features module.
"""

import ast
import logging
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

logger = logging.getLogger(__name__)


class DataLoader:
    """
    Handles data loading and train-test splitting for hierarchical model training.

    This class loads processed data (with features already engineered) and prepares:
    - BERT embeddings for each aspect
    - Engineered organizational features
    - Target labels

    Note: Feature engineering (encoding, scaling) should be done via
    app/ml/features pipeline before using this loader.
    """

    # Define aspect names
    ASPECTS = [
        "marketing",
        "technological",
        "financial",
        "management",
        "socio_economic",
    ]

    # Define organizational feature columns (these should match feature builder output)
    ORGANIZATIONAL_FEATURES = [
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

    def __init__(self, data_path: str, test_size: float = 0.2, random_state: int = 42):
        """
        Initialize the data loader.

        Args:
            data_path: Path to the processed CSV file (with engineered features)
            test_size: Fraction of data to use for testing
            random_state: Random seed for reproducibility
        """
        self.data_path = Path(data_path)
        self.test_size = test_size
        self.random_state = random_state

        self.df: Optional[pd.DataFrame] = None

        # Store processed data
        self.aspect_embeddings: Dict[str, np.ndarray] = {}
        self.organizational_features: Optional[np.ndarray] = None
        self.labels: Optional[np.ndarray] = None
        self.label_classes: Optional[np.ndarray] = None

        # Train-test splits
        self.splits: Dict[str, Tuple[Any, ...]] = {}

    def load_data(self) -> None:
        """Load and perform initial data cleaning."""
        logger.info(f"Loading data from {self.data_path}")

        self.df = pd.read_csv(self.data_path)
        logger.info(
            f"Loaded {len(self.df)} samples with {len(self.df.columns)} features"
        )

        # Drop unnecessary columns if present
        if "is_repeater" in self.df.columns:
            self.df.drop(columns=["is_repeater"], inplace=True)

        # Drop rows with missing Status
        initial_count = len(self.df)
        self.df.dropna(subset=["Status"], inplace=True)
        dropped_count = initial_count - len(self.df)

        if dropped_count > 0:
            logger.warning(f"Dropped {dropped_count} rows with missing Status")

        logger.info(f"Dataset shape after cleaning: {self.df.shape}")

    def parse_embedding(self, embedding_str: Any) -> np.ndarray:
        """
        Convert string representation of embeddings to numpy array.

        Args:
            embedding_str: String representation of list or actual list

        Returns:
            Numpy array of embeddings
        """
        if isinstance(embedding_str, str):
            return np.array(ast.literal_eval(embedding_str))
        return np.array(embedding_str)

    def prepare_aspect_embeddings(self) -> None:
        """Extract BERT embeddings for each aspect."""
        if self.df is None:
            raise ValueError("Data must be loaded first. Call load_data().")

        logger.info("Preparing aspect-specific BERT embeddings")

        for aspect in self.ASPECTS:
            embedding_col = f"{aspect}_bert_embeddings"

            if embedding_col not in self.df.columns:
                raise ValueError(f"Missing embedding column: {embedding_col}")

            # Parse embeddings
            embeddings = np.array(
                [self.parse_embedding(emb) for emb in self.df[embedding_col]]
            )

            self.aspect_embeddings[aspect] = embeddings
            logger.info(f"  {aspect}: {embeddings.shape}")

    def prepare_organizational_features(self) -> None:
        """
        Extract organizational features from engineered data.

        Note: Features should already be encoded and scaled by the
        feature engineering pipeline. This method just extracts them.
        """
        if self.df is None:
            raise ValueError("Data must be loaded first. Call load_data().")

        logger.info("Extracting organizational features")

        # Select available features
        available_features = [
            f for f in self.ORGANIZATIONAL_FEATURES if f in self.df.columns
        ]

        if not available_features:
            raise ValueError(
                "No organizational features found in dataset. "
                "Ensure features are engineered before loading."
            )

        logger.info(f"  Using {len(available_features)} organizational features")

        # Extract features (assume already encoded and scaled)
        self.organizational_features = self.df[available_features].values

        if self.organizational_features is not None:
            logger.info(f"  Final shape: {self.organizational_features.shape}")

    def prepare_labels(self) -> None:
        """
        Prepare target labels.

        Note: For compatibility, we encode labels here, but ideally
        this should also be handled by the feature pipeline.
        """
        if self.df is None:
            raise ValueError("Data must be loaded first. Call load_data().")

        logger.info("Preparing target labels")

        # Get unique classes
        label_classes_array = self.df["Status"].unique()
        self.label_classes = label_classes_array
        logger.info(f"  Target classes: {label_classes_array}")

        # Create numeric encoding
        label_to_idx = {label: idx for idx, label in enumerate(label_classes_array)}
        self.labels = np.array([label_to_idx[label] for label in self.df["Status"]])

        # Log class distribution
        logger.info("  Class distribution:")
        for idx, class_name in enumerate(label_classes_array):
            count = np.sum(self.labels == idx)
            percentage = count / len(self.labels) * 100
            logger.info(f"    {class_name}: {count} samples ({percentage:.1f}%)")

    def create_splits(self) -> None:
        """Create stratified train-test splits for all data sources."""
        logger.info(f"Creating train-test splits (test_size={self.test_size})")

        if self.labels is None:
            raise ValueError("Labels not prepared. Call prepare_labels() first.")

        # Create indices for splitting
        indices = np.arange(len(self.labels))
        train_idx, test_idx = train_test_split(
            indices,
            test_size=self.test_size,
            random_state=self.random_state,
            stratify=self.labels,
        )

        # Split aspect embeddings
        for aspect, embeddings in self.aspect_embeddings.items():
            X_train = embeddings[train_idx]
            X_test = embeddings[test_idx]
            y_train = self.labels[train_idx]
            y_test = self.labels[test_idx]

            self.splits[f"{aspect}_aspect"] = (X_train, X_test, y_train, y_test)
            logger.info(f"  {aspect}: train={X_train.shape}, test={X_test.shape}")

        # Split organizational features
        if self.organizational_features is None:
            raise ValueError("Organizational features not prepared.")

        X_train_org = self.organizational_features[train_idx]
        X_test_org = self.organizational_features[test_idx]
        y_train_org = self.labels[train_idx]
        y_test_org = self.labels[test_idx]

        self.splits["organizational"] = (
            X_train_org,
            X_test_org,
            y_train_org,
            y_test_org,
        )
        logger.info(
            f"  organizational: train={X_train_org.shape}, test={X_test_org.shape}"
        )

    def prepare_all(self) -> None:
        """Run complete data preparation pipeline."""
        self.load_data()
        self.prepare_aspect_embeddings()
        self.prepare_organizational_features()
        self.prepare_labels()
        self.create_splits()

        logger.info("Data preparation complete!")

    def get_split(
        self, name: str
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Get train-test split for a specific data source.

        Args:
            name: Name of the split (e.g., 'marketing_aspect', 'organizational')

        Returns:
            Tuple of (X_train, X_test, y_train, y_test)
        """
        if name not in self.splits:
            raise ValueError(
                f"Split '{name}' not found. Available: {list(self.splits.keys())}"
            )

        return self.splits[name]

    def get_label_classes(self) -> np.ndarray:
        """
        Get target label classes.

        Returns:
            Array of unique label classes
        """
        if self.label_classes is None:
            raise ValueError("Labels not prepared. Call prepare_labels() first.")

        return self.label_classes
