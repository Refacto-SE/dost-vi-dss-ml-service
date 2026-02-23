"""
Feature engineering pipeline.
Orchestrates multiple feature builders to create final feature set.
"""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from app.ml.features.base import BaseFeatureBuilder
from app.ml.features.registry import FeatureRegistry

logger = logging.getLogger(__name__)


class FeaturePipeline:
    """
    Orchestrates feature builders to create complete feature sets.

    The pipeline:
    1. Takes raw data
    2. Runs configured builders in sequence
    3. Combines outputs into final feature dataframe
    4. Optionally writes to CSV
    """

    def __init__(self, builder_names: Optional[List[str]] = None):
        """
        Initialize the feature pipeline.

        Args:
            builder_names: List of builder names to use. If None, uses all registered builders.
        """
        self.builder_names = builder_names
        self.builders: Dict[str, BaseFeatureBuilder] = {}
        self.is_fitted = False

        # Initialize builders
        self._initialize_builders()

    def _initialize_builders(self) -> None:
        """Initialize builder instances from registry."""
        all_builders = FeatureRegistry.get_all_builders()

        if self.builder_names is None:
            # Use all registered builders
            builder_names_to_use = list(all_builders.keys())
        else:
            builder_names_to_use = self.builder_names

        logger.info(f"Initializing {len(builder_names_to_use)} builders")

        for name in builder_names_to_use:
            try:
                builder_class = FeatureRegistry.get_builder(name)
                self.builders[name] = builder_class()
                logger.info(f"  Initialized: {name}")
            except KeyError as e:
                logger.error(f"  Failed to initialize builder '{name}': {e}")
                raise

    def fit(self, df: pd.DataFrame) -> "FeaturePipeline":
        """
        Fit all builders on training data.

        Args:
            df: Training dataframe

        Returns:
            Self for method chaining
        """
        logger.info("Fitting feature pipeline...")

        for name, builder in self.builders.items():
            logger.info(f"  Fitting {name}...")
            builder.fit(df)

        self.is_fitted = True
        logger.info("Feature pipeline fitted successfully")
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform data using fitted builders.

        Args:
            df: Dataframe to transform

        Returns:
            Dataframe with all transformed features

        Raises:
            RuntimeError: If pipeline not fitted
        """
        if not self.is_fitted:
            raise RuntimeError(
                "Pipeline must be fitted before transform. Call fit() first."
            )

        logger.info("Transforming features...")

        # Start with copy of original dataframe to preserve index
        result = df.copy()

        for name, builder in self.builders.items():
            logger.info(f"  Transforming with {name}...")
            features = builder.transform(df)

            # Merge features into result
            # Drop overlapping columns from result first
            overlapping = set(result.columns) & set(features.columns)
            if overlapping:
                result = result.drop(columns=overlapping)

            result = pd.concat([result, features], axis=1)

        logger.info(f"Transformation complete. Final shape: {result.shape}")
        return result

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Fit and transform in one step.

        Args:
            df: Dataframe to fit and transform

        Returns:
            Dataframe with all transformed features
        """
        return self.fit(df).transform(df)

    def get_feature_names(self) -> List[str]:
        """
        Get all feature names from all builders.

        Returns:
            List of all feature names
        """
        all_features = []
        for builder in self.builders.values():
            all_features.extend(builder.get_feature_names())
        return all_features

    def save_features(
        self,
        df: pd.DataFrame,
        output_path: Path | str,
        include_target: bool = False,
        target_column: str = "Status",
    ) -> None:
        """
        Transform and save features to CSV.

        Args:
            df: Dataframe to transform
            output_path: Path to save CSV
            include_target: Whether to include target column in output
            target_column: Name of target column (if include_target=True)
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        logger.info(f"Saving features to {output_path}")

        # Transform
        features = self.transform(df)

        # Add target if requested
        if include_target and target_column in df.columns:
            features[target_column] = df[target_column]

        # Save
        features.to_csv(output_path, index=False)
        logger.info(f"Saved {len(features)} rows with {len(features.columns)} columns")

    def get_builder_config(self) -> Dict[str, Any]:
        """
        Get configuration summary of all builders.

        Returns:
            Dictionary with builder configurations
        """
        config = {}
        for name, builder in self.builders.items():
            config[name] = {
                "fitted": builder.is_fitted,
                "feature_count": len(builder.get_feature_names()),
                "features": builder.get_feature_names(),
            }
        return config
