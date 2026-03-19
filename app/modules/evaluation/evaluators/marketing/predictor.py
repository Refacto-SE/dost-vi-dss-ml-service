"""
Marketing Predictor
Loads the trained marketing aspect model and returns success_score + confidence_score.
"""

from app.core.config import settings
from app.modules.evaluation.evaluators.base_predictor import BasePredictor


class MarketingPredictor(BasePredictor):
    """Runs inference with the trained marketing aspect classifier."""

    def __init__(self) -> None:
        super().__init__(
            model_path=settings.trained_models_dir
            / "aspect_models"
            / "marketing"
            / "model.pkl",
            aspect_label="Marketing",
        )
