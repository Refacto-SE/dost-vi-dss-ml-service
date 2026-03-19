"""
Technical Predictor
Loads the trained technological aspect model and returns success_score + confidence_score.
"""

from app.core.config import settings
from app.modules.evaluation.evaluators.base_predictor import BasePredictor


class TechnicalPredictor(BasePredictor):
    """Runs inference with the trained technical/technological aspect classifier."""

    def __init__(self) -> None:
        super().__init__(
            model_path=settings.trained_models_dir
            / "aspect_models"
            / "technological"
            / "model.pkl",
            aspect_label="Technical",
        )
