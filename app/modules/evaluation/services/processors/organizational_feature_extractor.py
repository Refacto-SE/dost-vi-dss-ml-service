"""
Organizational Feature Extractor
Encodes and scales organizational features using the saved OrganizationalFeatureBuilder
to produce the ``org_feature_vector`` consumed by the OrganizationalPredictor.
"""

import logging
import pickle
from typing import Any, Dict

import numpy as np
import pandas as pd

from app.core.config import settings
from app.ml.features.builders.organizational import OrganizationalFeatureBuilder

logger = logging.getLogger(__name__)

_BUILDER_PATH = settings.trained_models_dir / "organizational_scaler.pkl"

# Feature order must match training — see feature_schema.json
_FEATURE_COLS = [
    "profit_status",
    "organization_type",
    "enterprise_type",
    "years_operated",
    "total_workers",
    "ifund",
    "total_project_cost",
    "proponent_equity",
]

_CATEGORICAL_COLS = ["profit_status", "organization_type", "enterprise_type"]

_builder: OrganizationalFeatureBuilder | None = None


def _load_builder() -> OrganizationalFeatureBuilder:
    global _builder
    if _builder is None:
        with open(_BUILDER_PATH, "rb") as f:
            _builder = pickle.load(f)
        logger.info("Organizational feature builder loaded from %s", _BUILDER_PATH)
    if not isinstance(_builder, OrganizationalFeatureBuilder):
        raise TypeError(
            f"Expected OrganizationalFeatureBuilder, got {type(_builder).__name__}. "
            "Re-run training to regenerate organizational_scaler.pkl."
        )
    return _builder


class OrganizationalFeatureExtractor:
    """Converts raw extracted fields into a scaled feature vector for the organizational model."""

    def enrich(self, extracted_details: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build ``org_feature_vector`` from raw extracted details.

        The vector order matches ``trained_models/organizational_model/feature_schema.json``.

        Args:
            extracted_details: Dictionary produced by DocumentExtractor.to_dict()

        Returns:
            The same dictionary with ``org_feature_vector`` added.
        """
        builder = _load_builder()

        # Build a single-row DataFrame that mirrors the training schema
        row: Dict[str, Any] = {}
        for col in _FEATURE_COLS:
            val = extracted_details.get(col)
            if col in _CATEGORICAL_COLS:
                row[col] = str(val) if val is not None else "Unknown"
            else:
                row[col] = float(val) if val is not None else 0.0

        df = pd.DataFrame([row], columns=_FEATURE_COLS)

        try:
            transformed = builder.transform(df)
            feature_vector = transformed.to_numpy(dtype=np.float32)[0]
        except Exception as e:
            logger.warning(
                "OrganizationalFeatureBuilder transform failed (%s), using unscaled features",
                e,
            )
            feature_vector = df.to_numpy(dtype=np.float32)[0]

        extracted_details["org_feature_vector"] = feature_vector

        logger.info(
            "Organizational feature vector created (dim=%d)", len(feature_vector)
        )
        return extracted_details
