"""
Organizational Feature Extractor
Encodes and scales organizational features using the saved scaler/encoders
to produce the ``org_feature_vector`` consumed by the OrganizationalPredictor.
"""

import logging
import pickle
from typing import Any, Dict

import numpy as np
import pandas as pd

from app.core.config import settings

logger = logging.getLogger(__name__)

_SCALER_PATH = settings.trained_models_dir / "organizational_scaler.pkl"
_LABEL_ENCODER_PATH = settings.trained_models_dir / "label_encoder.pkl"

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

_scaler = None
_label_encoder = None


def _load_scaler():
    global _scaler
    if _scaler is None:
        with open(_SCALER_PATH, "rb") as f:
            _scaler = pickle.load(f)
        logger.info("Organizational scaler loaded from %s", _SCALER_PATH)
    return _scaler


def _load_label_encoder():
    global _label_encoder
    if _label_encoder is None:
        with open(_LABEL_ENCODER_PATH, "rb") as f:
            _label_encoder = pickle.load(f)
        logger.info("Label encoder loaded from %s", _LABEL_ENCODER_PATH)
    return _label_encoder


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
        scaler = _load_scaler()

        # Build a single-row DataFrame that mirrors the training schema
        row: Dict[str, Any] = {}
        for col in _FEATURE_COLS:
            val = extracted_details.get(col)
            if col in _CATEGORICAL_COLS:
                row[col] = str(val) if val is not None else "Unknown"
            else:
                row[col] = float(val) if val is not None else 0.0

        df = pd.DataFrame([row], columns=_FEATURE_COLS)

        # Encode categoricals — use the scaler's own label encoders if available,
        # otherwise fall back to simple ordinal mapping.
        if hasattr(scaler, "label_encoders"):
            for col in _CATEGORICAL_COLS:
                le = scaler.label_encoders.get(col)
                if le is not None:
                    val_str = str(df.at[0, col])
                    if val_str in le.classes_:
                        df.at[0, col] = int(le.transform([val_str])[0])
                    else:
                        logger.warning(
                            "Unseen category '%s' for '%s', defaulting to 0",
                            val_str,
                            col,
                        )
                        df.at[0, col] = 0
                else:
                    df.at[0, col] = 0
        else:
            # Fallback: simple hash-based encoding
            for col in _CATEGORICAL_COLS:
                df.at[0, col] = abs(hash(str(df.at[0, col]))) % 100

        df = df.astype(np.float64)

        # Scale
        try:
            scaled = scaler.transform(df)
        except Exception as e:
            logger.warning("Scaler transform failed (%s), using unscaled features", e)
            scaled = df.values

        feature_vector = scaled[0].astype(np.float32)
        extracted_details["org_feature_vector"] = feature_vector

        logger.info(
            "Organizational feature vector created (dim=%d)", len(feature_vector)
        )
        return extracted_details
