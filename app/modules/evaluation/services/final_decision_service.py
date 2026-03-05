"""
Decision Service
Uses the trained final_decision_model to produce a meta-evaluation
from the base model probability vectors.
"""

import json
import logging
import pickle
from typing import List, Tuple

import numpy as np

from app.core.config import settings
from app.modules.evaluation.constants import (
    PROBA_MAPPING,
    SCORE_THRESHOLDS,
    SECTION_ID_TO_MODEL_KEY,
    get_final_decision_model_metadata,
)
from app.modules.evaluation.dto import SectionEvaluationDto

logger = logging.getLogger(__name__)

_MODEL_PATH = settings.trained_models_dir / "final_decision_model" / "model.pkl"
_LABEL_ENCODER_PATH = settings.trained_models_dir / "label_encoder.pkl"
_CONFIG_PATH = settings.trained_models_dir / "final_decision_model" / "config.json"
_SCHEMA_PATH = (
    settings.trained_models_dir / "final_decision_model" / "feature_schema.json"
)

_model = None
_label_encoder = None


def _load_model():
    global _model
    if _model is None:
        with open(_MODEL_PATH, "rb") as f:
            _model = pickle.load(f)
        logger.info("Final decision model loaded from %s", _MODEL_PATH)
    return _model


def _load_label_encoder():
    global _label_encoder
    if _label_encoder is None:
        with open(_LABEL_ENCODER_PATH, "rb") as f:
            _label_encoder = pickle.load(f)
        logger.info("Label encoder loaded from %s", _LABEL_ENCODER_PATH)
    return _label_encoder


def _load_base_model_order() -> List[str]:
    """
    Read the base model order from ``config.json`` so it stays in sync
    with training.  Falls back to a hardcoded list if the file is missing.
    """
    if _CONFIG_PATH.exists():
        try:
            with open(_CONFIG_PATH) as f:
                cfg = json.load(f)
            raw: List[str] = cfg.get("base_models", [])
            # Normalise: strip trailing ``_aspect`` so keys match our model_key values.
            return [m.removesuffix("_aspect") for m in raw]
        except Exception as exc:
            logger.warning("Could not read %s: %s — using fallback", _CONFIG_PATH, exc)

    return [
        "marketing",
        "technological",
        "financial",
        "management",
        "socio_economic",
        "organizational",
    ]


def _load_num_classes() -> int:
    """Read ``num_classes_per_model`` from ``feature_schema.json``."""
    meta = get_final_decision_model_metadata()
    return meta.num_classes


class DecisionService:
    """
    Builds a meta-feature vector from section-level predict_proba outputs
    and feeds it to the final_decision_model for an overall verdict.
    """

    def predict(
        self,
        sections: List[SectionEvaluationDto],
        section_probas: dict[str, np.ndarray] | None = None,
    ) -> Tuple[float, float, str]:
        """
        Produce (overall_success_rate, overall_confidence, status_label).

        Args:
            sections: List of section evaluation results.
            section_probas: Optional dict mapping base-model name →
                            predict_proba array (shape (n_classes,)).
                            If None, probabilities are approximated from
                            success_score / confidence_score.

        Returns:
            Tuple of (overall_success_rate, overall_confidence, status_label).
        """
        model = _load_model()
        label_encoder = _load_label_encoder()
        base_model_order = _load_base_model_order()
        num_classes = _load_num_classes()

        # Build the meta-feature vector
        meta_features: list[float] = []

        for base_key in base_model_order:
            if section_probas and base_key in section_probas:
                proba = section_probas[base_key]
            else:
                proba = self._approximate_proba(base_key, sections, num_classes)
            # Pad / truncate to exactly num_classes
            proba = self._normalize_proba(proba, num_classes)
            meta_features.extend(proba.tolist())

        meta_vec = np.array(meta_features, dtype=np.float64).reshape(1, -1)

        # Predict
        proba_out: np.ndarray = model.predict_proba(meta_vec)[0]
        predicted_class: int = int(np.argmax(proba_out))
        confidence: float = float(proba_out[predicted_class]) * 100

        # Map class index to label
        status_label: str = str(label_encoder.inverse_transform([predicted_class])[0])

        # Success rate: weighted average of class indices
        n = len(proba_out)
        success_rate = float(sum(proba_out[i] * ((i + 1) / n) for i in range(n))) * 100

        logger.info(
            "Final decision — class=%d (%s), success=%.1f, confidence=%.1f",
            predicted_class,
            status_label,
            success_rate,
            confidence,
        )
        return round(success_rate, 2), round(confidence, 2), status_label

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _approximate_proba(
        base_key: str,
        sections: List[SectionEvaluationDto],
        num_classes: int = 3,
    ) -> np.ndarray:
        """
        Approximate a probability distribution from the section score.

        If the section is not found (e.g. marketing has no dedicated section_id
        mapping), returns a uniform distribution.
        """
        section = None
        for sid, key in SECTION_ID_TO_MODEL_KEY.items():
            if key == base_key:
                section = next((s for s in sections if s.section_id == sid), None)
                break

        # Marketing evaluator doesn't have a mapped section_id — try name match
        if section is None and base_key == "marketing":
            # Marketing doesn't appear in our 6 sections; approximate from avg
            avg_score = float(
                np.mean([s.success_score for s in sections]) if sections else 50.0
            )
            return DecisionService._score_to_proba(avg_score)

        if section is None:
            return np.array([1 / num_classes] * num_classes)

        return DecisionService._score_to_proba(section.success_score)

    @staticmethod
    def _score_to_proba(score: float) -> np.ndarray:
        """Convert a 0-100 score to a rough probability vector using configured mapping."""
        if score >= SCORE_THRESHOLDS.proba_high:
            return np.array(PROBA_MAPPING.high)
        elif score >= SCORE_THRESHOLDS.proba_mid:
            return np.array(PROBA_MAPPING.mid)
        else:
            return np.array(PROBA_MAPPING.low)

    @staticmethod
    def _normalize_proba(proba: np.ndarray, num_classes: int = 3) -> np.ndarray:
        """Ensure proba has exactly *num_classes* elements and sums to 1."""
        if len(proba) < num_classes:
            proba = np.pad(proba, (0, num_classes - len(proba)))
        elif len(proba) > num_classes:
            proba = proba[:num_classes]
        total = proba.sum()
        if total > 0:
            proba = proba / total
        else:
            proba = np.ones(num_classes) / num_classes
        return proba
