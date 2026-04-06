"""
Aspect-specific model configuration.

Configuration for training aspect-specific models (marketing, technological,
financial, management, socio-economic) using BERT embeddings.
"""

from dataclasses import dataclass
from typing import Optional

from app.core.config import settings


@dataclass
class AspectConfig:
    """Configuration for aspect-specific model training."""

    aspect_name: str
    embedding_dimension: Optional[int] = None

    # Aspect-specific settings
    use_grid_search: bool = True
    enable_feature_scaling: bool = False  # BERT embeddings are pre-normalized

    def __post_init__(self):
        """Validate aspect name."""
        if self.aspect_name not in settings.EXPECTED_ASPECTS:
            raise ValueError(
                f"Invalid aspect name: {self.aspect_name}. "
                f"Must be one of {settings.EXPECTED_ASPECTS}"
            )


__all__ = ["AspectConfig"]
