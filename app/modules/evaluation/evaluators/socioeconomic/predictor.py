"""
Socio-Economic Predictor
Loads the trained socio-economic aspect model and returns success_score + confidence_score.
"""

from app.core.config import settings
from app.modules.evaluation.evaluators.base_predictor import BasePredictor


class SocioEconomicPredictor(BasePredictor):
    """Runs inference with the trained socio-economic aspect classifier."""

    def __init__(self) -> None:
        super().__init__(
            model_path=settings.trained_models_dir
            / "aspect_models"
            / "socio_economic"
            / "model.pkl",
            aspect_label="Socio-economic",
        )
