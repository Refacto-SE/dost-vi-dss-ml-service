"""
Encoder utilities for categorical features.
"""

from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray
from sklearn.preprocessing import LabelEncoder, OneHotEncoder


class SafeLabelEncoder(LabelEncoder):
    """
    Label encoder that handles unseen categories gracefully.

    Extends sklearn's LabelEncoder to handle unseen categories
    during transform by mapping them to a default value.
    """

    def __init__(self, default_value: int = -1):
        """
        Initialize safe label encoder.

        Args:
            default_value: Value to use for unseen categories
        """
        super().__init__()
        self.default_value = default_value

    def transform(self, y: ArrayLike) -> NDArray[Any]:
        """
        Transform labels to encoded values, handling unseen categories.

        Args:
            y: Labels to transform

        Returns:
            Encoded labels
        """
        # Convert to array if needed
        y_array = np.asarray(y)

        # Map unseen categories to default
        y_safe = []
        for label in y_array:
            if label in self.classes_:
                y_safe.append(label)
            else:
                # Use first class as default
                y_safe.append(self.classes_[0])

        return np.asarray(super().transform(y_safe))


class EncoderFactory:
    """Factory for creating different types of encoders."""

    _encoders = {
        "label": LabelEncoder,
        "safe_label": SafeLabelEncoder,
        "onehot": OneHotEncoder,
    }

    @classmethod
    def create(cls, encoder_type: str = "label", **kwargs: Any) -> Any:
        """
        Create an encoder instance.

        Args:
            encoder_type: Type of encoder ('label', 'safe_label', 'onehot')
            **kwargs: Additional arguments to pass to encoder constructor

        Returns:
            Encoder instance

        Raises:
            ValueError: If encoder_type is not supported
        """
        if encoder_type not in cls._encoders:
            raise ValueError(
                f"Unknown encoder type: {encoder_type}. "
                f"Available: {list(cls._encoders.keys())}"
            )

        return cls._encoders[encoder_type](**kwargs)

    @classmethod
    def list_encoders(cls) -> list[str]:
        """Get list of available encoder types."""
        return list(cls._encoders.keys())
