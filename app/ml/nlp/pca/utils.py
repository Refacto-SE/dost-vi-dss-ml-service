"""Shared utility for loading and caching PCA models at inference time."""

import logging
import pickle
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# Module-level cache keyed by resolved Path
_pca_cache: dict[Path, Any] = {}


def load_pca_model(pca_path: Path) -> Any:
    """Load a fitted sklearn PCA model from *pca_path*, caching it in memory.

    Args:
        pca_path: Absolute path to the ``.pkl`` PCA model file.

    Returns:
        The fitted ``sklearn.decomposition.PCA`` instance.

    Raises:
        FileNotFoundError: If *pca_path* does not exist.
    """
    pca_path = pca_path.resolve()
    if pca_path not in _pca_cache:
        with open(pca_path, "rb") as fh:
            _pca_cache[pca_path] = pickle.load(fh)
        logger.info("PCA model loaded from %s", pca_path)
    return _pca_cache[pca_path]
