"""
Socio-Economic Predictor
Loads the trained socio-economic aspect model and returns success_score + confidence_score.
"""

import logging
import pickle
from typing import Tuple

import numpy as np

from app.core.config import settings

logger = logging.getLogger(__name__)

_MODEL_PATH = (
    settings.trained_models_dir / "aspect_models" / "socio_economic" / "model.pkl"
)

_model = None


def _load_model():
    global _model
    if _model is None:
        with open(_MODEL_PATH, "rb") as f:
            _model = pickle.load(f)
        logger.info("Socio-economic aspect model loaded from %s", _MODEL_PATH)
    return _model


class SocioEconomicPredictor:
    """Runs inference with the trained socio-economic aspect classifier."""

    def predict(self, feature_vector: np.ndarray) -> Tuple[float, float]:
        """
        Predict success score and confidence for the socio-economic aspect.

        Args:
            feature_vector: 1-D numpy array of BERT embeddings (dim=384).

        Returns:
            Tuple of (success_score, confidence_score) both in [0, 100].
        """
        model = _load_model()
        vec = feature_vector.reshape(1, -1)

        proba: np.ndarray = model.predict_proba(vec)[0]
        predicted_class: int = int(np.argmax(proba))
        confidence_score: float = float(proba[predicted_class]) * 100

        n_classes = len(proba)
        success_score: float = ((predicted_class + 1) / n_classes) * 100

        logger.debug(
            "Socio-economic prediction — class=%d, success=%.1f, confidence=%.1f",
            predicted_class,
            success_score,
            confidence_score,
        )
        return success_score, confidence_score
