"""
Scaler utilities for feature normalization.
"""

from typing import Any

from sklearn.preprocessing import MinMaxScaler, RobustScaler, StandardScaler


class ScalerFactory:
    """Factory for creating different types of scalers."""

    _scalers = {
        "standard": StandardScaler,
        "minmax": MinMaxScaler,
        "robust": RobustScaler,
    }

    @classmethod
    def create(cls, scaler_type: str = "standard", **kwargs: Any) -> Any:
        """
        Create a scaler instance.

        Args:
            scaler_type: Type of scaler ('standard', 'minmax', 'robust')
            **kwargs: Additional arguments to pass to scaler constructor

        Returns:
            Scaler instance

        Raises:
            ValueError: If scaler_type is not supported
        """
        if scaler_type not in cls._scalers:
            raise ValueError(
                f"Unknown scaler type: {scaler_type}. "
                f"Available: {list(cls._scalers.keys())}"
            )

        return cls._scalers[scaler_type](**kwargs)

    @classmethod
    def list_scalers(cls) -> list[str]:
        """Get list of available scaler types."""
        return list(cls._scalers.keys())
