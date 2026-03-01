"""
ML module configuration — backward-compatibility shim.

All settings are now consolidated in ``app.core.config.Settings``.
Import ``ml_settings`` from here if you only need ML data-path helpers;
it points to the single global ``settings`` instance.
"""

from app.core.config import settings

# Backward-compatible alias so existing ``from app.ml.config import ml_settings``
# calls continue to work without changes.
ml_settings = settings

__all__ = ["ml_settings"]
