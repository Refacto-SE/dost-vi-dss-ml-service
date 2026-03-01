"""
Data loader module for hierarchical ML pipeline.

Handles data loading, label preparation, and train-test splitting.
Feature engineering is delegated to app/ml/features module.
Target variable is driven by TargetConfig (Status or repayment_class).
"""

import ast
import logging
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler

from app.ml.training.config.target_config import TargetConfig

logger = logging.getLogger(__name__)


class DataLoader:
    """Handles data loading and train-test splitting for hierarchical model training.

    This class loads processed data (with features already engineered) and prepares:
    - BERT embeddings for each aspect
    - Engineered organizational features
    - Target labels (determined by TargetConfig)

    Note: Feature engineering (encoding, scaling) should be done via
    app/ml/features pipeline before using this loader.
    """

    ASPECTS = [
        "marketing",
        "technological",
        "financial",
        "management",
        "socio_economic",
    ]

    ORGANIZATIONAL_FEATURES = [
        "profit_status",
        "organization_type",
        "enterprise_type",
        "years_operated",
        "total_workers",
        "ifund",
        "total_project_cost",
        "proponent_equity",
    ]

    def __init__(
        self,
        data_path: str,
        target_config: Optional[TargetConfig] = None,
        test_size: float = 0.2,
        random_state: int = 42,
    ):
        """Initialize the data loader.

        Args:
            data_path: Path to the processed CSV file (with engineered features)
            target_config: Target variable configuration (defaults to Status)
            test_size: Fraction of data to use for testing
            random_state: Random seed for reproducibility
        """
        self.data_path = Path(data_path)
        self.target_config = target_config or TargetConfig()
        self.test_size = test_size
        self.random_state = random_state

        self.df: Optional[pd.DataFrame] = None

        # Store processed data
        self.aspect_embeddings: Dict[str, np.ndarray] = {}
        self.organizational_features: Optional[np.ndarray] = None
        self.labels: Optional[np.ndarray] = None
        self.label_classes: Optional[np.ndarray] = None

        # Fitted transformers for organizational features (saved after training)
        self.org_scaler: Optional[StandardScaler] = None
        self.org_label_encoders: Dict[str, LabelEncoder] = {}

        # Train-test splits
        self.splits: Dict[str, Tuple[Any, ...]] = {}

    def load_data(self) -> None:
        """Load and perform initial data cleaning."""
        logger.info(f"Loading data from {self.data_path}")
        logger.info(f"Target variable: {self.target_config.target.value}")

        self.df = pd.read_csv(self.data_path)
        logger.info(
            f"Loaded {len(self.df)} samples with {len(self.df.columns)} features"
        )

        # Drop unnecessary columns if present
        cols_to_drop = ["is_repeater"]
        cols_present = [c for c in cols_to_drop if c in self.df.columns]
        if cols_present:
            self.df.drop(columns=cols_present, inplace=True)
            logger.info(f"Dropped columns: {cols_present}")

        # Drop rows with missing values in the target column
        target_col = self.target_config.label_column
        initial_count = len(self.df)
        self.df.dropna(subset=[target_col], inplace=True)
        dropped_count = initial_count - len(self.df)

        if dropped_count > 0:
            logger.warning(f"Dropped {dropped_count} rows with missing {target_col}")

        logger.info(f"Dataset shape after cleaning: {self.df.shape}")

    def prepare_aspect_embeddings(self) -> None:
        """Extract BERT embeddings for each aspect."""
        if self.df is None:
            raise ValueError("Data must be loaded first. Call load_data().")

        logger.info("Preparing aspect-specific BERT embeddings")

        for aspect in self.ASPECTS:
            embedding_col = f"{aspect}_bert_embeddings"

            if embedding_col not in self.df.columns:
                raise ValueError(f"Missing embedding column: {embedding_col}")

            embeddings = np.array(
                [self._parse_embedding(emb) for emb in self.df[embedding_col]]
            )

            self.aspect_embeddings[aspect] = embeddings
            logger.info(f"  {aspect}: {embeddings.shape}")

    def prepare_organizational_features(self) -> None:
        """Encode, scale, and extract organizational features from raw data.

        Fits a LabelEncoder per categorical column and a StandardScaler on all
        columns so that the same transformers can be persisted and reused at
        inference time.  The fitted transformers are stored in
        ``self.org_scaler`` and ``self.org_label_encoders``.
        """
        if self.df is None:
            raise ValueError("Data must be loaded first. Call load_data().")

        logger.info("Extracting and scaling organizational features")

        available_features = [
            f for f in self.ORGANIZATIONAL_FEATURES if f in self.df.columns
        ]

        if not available_features:
            raise ValueError(
                "No organizational features found in dataset. "
                "Ensure features are engineered before loading."
            )

        categorical_cols = ["profit_status", "organization_type", "enterprise_type"]
        categorical_cols = [c for c in categorical_cols if c in available_features]

        logger.info(f"  Using {len(available_features)} organizational features")

        df_org = self.df[available_features].copy()

        # Fit and apply label encoders for categorical columns
        self.org_label_encoders = {}
        for col in categorical_cols:
            le = LabelEncoder()
            le.fit(df_org[col].astype(str).dropna())
            self.org_label_encoders[col] = le

            def _encode(v: Any, _le: LabelEncoder = le) -> int:
                s = str(v)
                if s in _le.classes_:
                    return int(np.asarray(_le.transform([s])).item())
                return 0

            df_org[col] = df_org[col].apply(_encode)
            logger.info(
                f"  Fitted LabelEncoder for '{col}' ({len(le.classes_)} classes)"
            )

        df_org = df_org.astype(np.float64)

        # Fit scaler on the encoded features only (no target columns)
        self.org_scaler = StandardScaler()
        self.org_scaler.fit(df_org)
        # Attach label encoders so inference can reuse them from the same object
        self.org_scaler.label_encoders = self.org_label_encoders  # type: ignore[attr-defined]
        logger.info("  Fitted StandardScaler on organizational features")

        self.organizational_features = self.org_scaler.transform(df_org)

        assert self.organizational_features is not None
        logger.info(f"  Final shape: {self.organizational_features.shape}")

    def prepare_labels(self) -> None:
        """Prepare target labels based on the active TargetConfig."""
        if self.df is None:
            raise ValueError("Data must be loaded first. Call load_data().")

        if self.target_config.is_status_target:
            self._prepare_status_labels()
        else:
            self._prepare_repayment_labels()

    def _prepare_status_labels(self) -> None:
        """Prepare Status as the target variable."""
        assert self.df is not None

        logger.info("Preparing target labels (target: Status)")

        label_classes_array = self.df["Status"].unique()
        self.label_classes = label_classes_array
        logger.info(f"  Target classes: {label_classes_array}")

        label_to_idx = {label: idx for idx, label in enumerate(label_classes_array)}
        self.labels = np.array([label_to_idx[label] for label in self.df["Status"]])

        self._log_class_distribution()

    def _prepare_repayment_labels(self) -> None:
        """Prepare repayment classification as the target variable."""
        assert self.df is not None

        logger.info("Preparing target labels (target: repayment_class)")

        col = self.target_config.repayment_column
        if col not in self.df.columns:
            raise ValueError(
                f"Column '{col}' not found in dataset. "
                "Cannot prepare repayment target labels."
            )

        # Classify repayment rates into categories
        repayment_classes = self.df[col].apply(self.target_config.classify_repayment)

        self.label_classes = np.array(self.target_config.repayment_class_labels)
        label_to_idx = {
            label: idx
            for idx, label in enumerate(self.target_config.repayment_class_labels)
        }
        self.labels = np.array([label_to_idx[label] for label in repayment_classes])

        logger.info(
            f"  Thresholds: Low < {self.target_config.repayment_low_threshold}% | "
            f"Medium < {self.target_config.repayment_medium_threshold}% | "
            f"High >= {self.target_config.repayment_medium_threshold}%"
        )
        self._log_class_distribution()

    def _log_class_distribution(self) -> None:
        """Log the distribution of target labels."""
        if self.labels is None or self.label_classes is None:
            return

        logger.info("  Class distribution:")
        for idx, class_name in enumerate(self.label_classes):
            count = int(np.sum(self.labels == idx))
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
        self.prepare_labels()

        # Drop repayment_rate after labels are prepared — it must not become a feature
        if self.df is not None and "repayment_rate" in self.df.columns:
            self.df.drop(columns=["repayment_rate"], inplace=True)
            logger.info("Dropped column: repayment_rate (used only for target labels)")

        self.prepare_organizational_features()
        self.create_splits()

        logger.info("Data preparation complete!")

    def get_split(
        self, name: str
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Get train-test split for a specific data source.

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
        """Get target label classes.

        Returns:
            Array of unique label classes
        """
        if self.label_classes is None:
            raise ValueError("Labels not prepared. Call prepare_labels() first.")

        return self.label_classes

    @staticmethod
    def _parse_embedding(embedding_str: Any) -> np.ndarray:
        """Convert string representation of embeddings to numpy array.

        Args:
            embedding_str: String representation of list or actual list

        Returns:
            Numpy array of embeddings
        """
        if isinstance(embedding_str, str):
            return np.array(ast.literal_eval(embedding_str))
        return np.array(embedding_str)
