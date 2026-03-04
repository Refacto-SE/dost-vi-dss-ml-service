"""
Organizational Predictor
Loads the trained organizational model and returns success_score + confidence_score.
"""

from app.core.config import settings
from app.modules.evaluation.evaluators.base_predictor import BasePredictor


class OrganizationalPredictor(BasePredictor):
    """Runs inference with the trained organizational classifier."""

    def __init__(self) -> None:
        super().__init__(
            model_path=settings.trained_models_dir
            / "organizational_model"
            / "model.pkl",
            aspect_label="Organizational",
        )
