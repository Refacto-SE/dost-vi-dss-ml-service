"""
Abstract base class for feature builders.
All feature builders must inherit from this class.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List

import pandas as pd


class BaseFeatureBuilder(ABC):
    """
    Abstract base class for feature builders.

    Each builder is responsible for extracting and transforming
    a specific set of features from the raw data.
    """

    def __init__(self, config: Dict[str, Any] | None = None):
        """
        Initialize the feature builder.

        Args:
            config: Optional configuration dictionary
        """
        self.config = config or {}
        self.is_fitted = False
        self.feature_names: List[str] = []

    @abstractmethod
    def fit(self, df: pd.DataFrame) -> "BaseFeatureBuilder":
        """
        Fit the feature builder on training data.

        This method should learn any necessary transformations
        (e.g., encoders, scalers) from the training data.

        Args:
            df: Training dataframe

        Returns:
            Self for method chaining
        """
        pass

    @abstractmethod
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform the data using fitted transformations.

        Args:
            df: Dataframe to transform

        Returns:
            Dataframe with transformed features
        """
        pass

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Fit and transform in one step.

        Args:
            df: Dataframe to fit and transform

        Returns:
            Dataframe with transformed features
        """
        return self.fit(df).transform(df)

    @abstractmethod
    def get_feature_names(self) -> List[str]:
        """
        Get the names of features produced by this builder.

        Returns:
            List of feature names
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Get the name of this feature builder.

        Returns:
            Builder name
        """
        pass
