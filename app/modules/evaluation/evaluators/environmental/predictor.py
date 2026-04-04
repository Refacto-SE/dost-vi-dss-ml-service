"""
Environmental Predictor
Loads the trained environmental aspect model and returns success_score + confidence_score.
"""

from app.core.config import settings
from app.modules.evaluation.evaluators.base_predictor import BasePredictor


class EnvironmentalPredictor(BasePredictor):
    """Runs inference with the trained environmental aspect classifier."""

    def __init__(self) -> None:
        super().__init__(
            model_path=settings.trained_models_dir
            / "aspect_models"
            / "environmental"
            / "model.pkl",
            aspect_label="Environmental",
        )
