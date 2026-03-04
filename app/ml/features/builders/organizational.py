"""
Organizational feature builder.
Handles numeric and categorical organizational features.
"""

import logging
from typing import Any, Dict, List

import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder, StandardScaler

from app.ml.features.base import BaseFeatureBuilder

logger = logging.getLogger(__name__)


class OrganizationalFeatureBuilder(BaseFeatureBuilder):
    """
    Builds organizational features from raw data.

    Handles:
    - Categorical encoding (profit_status, organization_type, enterprise_type)
    - Numeric features (years_operated, total_workers, etc.)
    - Missing value imputation
    - Feature scaling
    """

    # Define organizational feature columns
    ORGANIZATIONAL_FEATURES = [
        "profit_status",
        "organization_type",
        "enterprise_type",
        "years_operated",
        "total_workers",
        "ifund",
        "total_project_cost",
        "proponent_equity",
        # "repayment_rate",
    ]

    def __init__(self, config: Dict[str, Any] | None = None):
        """
        Initialize the organizational feature builder.

        Args:
            config: Optional configuration dictionary
        """
        super().__init__(config)

        # Feature configuration
        self.features_to_use = self.config.get("features", self.ORGANIZATIONAL_FEATURES)

        # Transformers
        self.label_encoders: Dict[str, LabelEncoder] = {}
        self.scaler: StandardScaler | None = None

        # Feature tracking
        self.categorical_cols: List[str] = []
        self.numeric_cols: List[str] = []
        self.available_features: List[str] = []

    @property
    def name(self) -> str:
        """Get builder name."""
        return "organizational"

    def fit(self, df: pd.DataFrame) -> "OrganizationalFeatureBuilder":
        """
        Fit encoders and scalers on training data.

        Args:
            df: Training dataframe

        Returns:
            Self for method chaining
        """
        logger.info(f"Fitting {self.name} feature builder")

        # Select available features
        self.available_features = [f for f in self.features_to_use if f in df.columns]

        if not self.available_features:
            raise ValueError(
                f"No organizational features found in dataset. "
                f"Expected: {self.features_to_use}"
            )

        logger.info(f"  Using {len(self.available_features)} organizational features")

        # Extract features
        df_org = df[self.available_features].copy()

        # Identify categorical and numeric columns
        # Always treat the known categorical columns as categorical regardless
        # of the dtype present in the training DataFrame (they may already be
        # encoded as integers by an upstream pipeline step).
        known_categorical = {"profit_status", "organization_type", "enterprise_type"}
        self.categorical_cols = [
            col for col in self.available_features if col in known_categorical
        ]
        self.numeric_cols = [
            col for col in self.available_features if col not in known_categorical
        ]

        logger.info(f"  Categorical features: {len(self.categorical_cols)}")
        logger.info(f"  Numeric features: {len(self.numeric_cols)}")

        # Fit label encoders for categorical features
        for col in self.categorical_cols:
            le = LabelEncoder()
            # Fit on non-null values, always as strings so fit and inference
            # are consistent regardless of upstream dtype.
            non_null_values = df_org[col].astype(str).dropna()
            le.fit(non_null_values)
            self.label_encoders[col] = le
            logger.info(f"  Fitted encoder for '{col}' ({len(le.classes_)} classes)")

        # Fit scaler on all features
        # First encode categorical temporarily for fitting
        df_encoded = self._encode_categorical(df_org)
        df_encoded = df_encoded.astype(np.float64)

        # Fit scaler
        self.scaler = StandardScaler()
        self.scaler.fit(df_encoded)
        logger.info("  Fitted StandardScaler")

        # Update feature names
        self.feature_names = self.available_features.copy()

        self.is_fitted = True
        logger.info(f"{self.name} feature builder fitted successfully")
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform data using fitted encoders and scalers.

        Args:
            df: Dataframe to transform

        Returns:
            Dataframe with transformed organizational features
        """
        if not self.is_fitted:
            raise RuntimeError(f"{self.name} builder not fitted. Call fit() first.")

        logger.info(f"Transforming with {self.name} feature builder")

        # Extract features
        df_org = df[self.available_features].copy()

        # Encode categorical features
        df_encoded = self._encode_categorical(df_org)
        df_encoded = df_encoded.astype(np.float64)

        # Scale features
        if self.scaler is None:
            raise RuntimeError("Scaler not initialized")

        scaled_features = self.scaler.transform(df_encoded)

        # Create output dataframe with same index as input
        result = pd.DataFrame(
            scaled_features, columns=self.available_features, index=df.index
        )

        logger.info(f"  Output shape: {result.shape}")
        return result

    def _encode_categorical(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Encode categorical columns using fitted label encoders.

        Args:
            df: Dataframe with categorical columns

        Returns:
            Dataframe with encoded categorical columns
        """
        df_encoded = df.copy()

        for col in self.categorical_cols:
            if col not in self.label_encoders:
                continue

            le = self.label_encoders[col]

            # Handle unseen categories by mapping them to -1 or most frequent
            def encode_value(val: Any) -> Any:
                if pd.isna(val):
                    return val  # Keep NaN for now
                val_str = str(val)
                if val_str in le.classes_:
                    encoded = np.asarray(le.transform([val_str]))
                    return int(encoded[0])  # type: ignore[arg-type]
                else:
                    # Unseen category - use first class as default
                    logger.warning(
                        f"Unseen category '{val_str}' in '{col}', "
                        f"mapping to '{le.classes_[0]}'"
                    )
                    encoded = np.asarray(le.transform([le.classes_[0]]))
                    return int(encoded[0])  # type: ignore[arg-type]

            df_encoded[col] = df[col].apply(encode_value)  # type: ignore[arg-type]

        return df_encoded

    def get_feature_names(self) -> List[str]:
        """
        Get list of feature names.

        Returns:
            List of organizational feature names
        """
        return self.feature_names

    def get_encoders(self) -> Dict[str, LabelEncoder]:
        """
        Get fitted label encoders.

        Returns:
            Dictionary of label encoders by column name
        """
        return self.label_encoders.copy()

    def get_scaler(self) -> StandardScaler | None:
        """
        Get fitted scaler.

        Returns:
            StandardScaler instance or None if not fitted
        """
        return self.scaler
