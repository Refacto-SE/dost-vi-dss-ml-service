import logging
import numpy as np
import pickle
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# Suppress SHAP internal debug logs
logging.getLogger("shap").setLevel(logging.WARNING)
logging.getLogger("shap.explainers").setLevel(logging.WARNING)

_explainer_cache: dict[Path, Any] = {}


def create_shap_explainer(model, background_shape=(1, 384)):
    """
    Automates the SHAP explainer initialization by trying TreeExplainer,
    then falling back to KernelExplainer if the model type is not supported.
    """
    import shap

    model_name = type(model).__name__

    try:
        explainer = shap.TreeExplainer(model)
        logger.info(f"SHAP explainer for {model_name} initialised (TreeExplainer)")
        return explainer
    except Exception as e:
        logger.info(
            f"TreeExplainer failed for {model_name}: {e}. Falling back to KernelExplainer."
        )

        try:
            background = np.zeros(background_shape)
            predict_fn = getattr(model, "predict_proba", model.predict)
            explainer = shap.KernelExplainer(predict_fn, background)
            logger.info(
                f"SHAP explainer for {model_name} initialised (KernelExplainer)"
            )
            return explainer
        except Exception as e2:
            logger.error(
                f"Failed to initialise any SHAP explainer for {model_name}: {e2}"
            )
            raise


def get_explainer_for_model(model_path: Path, background_shape=(1, 384)):
    """Loads a model from a path and returns a cached SHAP explainer."""
    if model_path not in _explainer_cache:
        try:
            with open(model_path, "rb") as f:
                model = pickle.load(f)
            _explainer_cache[model_path] = create_shap_explainer(
                model, background_shape=background_shape
            )
        except Exception as e:
            logger.warning(
                "Could not initialise SHAP explainer from %s: %s", model_path, e
            )
            _explainer_cache[model_path] = None
    return _explainer_cache[model_path]
