"""
Environmental Predictor
Rule-based scorer for the environmental & health impact / gender sensitivity aspect.
No dedicated sklearn model is currently trained for this aspect; scoring is
derived from structured heuristics until a model is available.
"""

import logging
from typing import Any, Dict, Tuple

logger = logging.getLogger(__name__)


class EnvironmentalPredictor:
    """
    Produces a (success_score, confidence_score) pair for the environmental aspect.

    The confidence is lower than BERT-based aspects because no probabilistic
    classifier backs this — it is rule-derived.
    """

    def predict(self, data: Dict[str, Any]) -> Tuple[float, float]:
        """
        Score the environmental aspect from extracted project data.

        Args:
            data: Extracted project data dictionary.

        Returns:
            Tuple of (success_score, confidence_score) both in [0, 100].
        """
        environmental_aspect = data.get("environmental_aspect", "")
        health_aspect = data.get("health_aspect", "")
        gender_aspect = data.get("gender_aspect", "")

        score = 0.0

        # Environmental impact sub-score (max 25)
        env_len = len(environmental_aspect)
        if env_len > 100:
            score += 25
        elif env_len > 50:
            score += 15

        # Health & safety sub-score (max 25)
        health_len = len(health_aspect)
        if health_len > 100:
            score += 25
        elif health_len > 50:
            score += 15

        # Gender sensitivity sub-score (max 25)
        gender_len = len(gender_aspect)
        if gender_len > 100:
            score += 25
        elif gender_len > 50:
            score += 15

        # Compliance / certifications bonus (max 15)
        compliance_keywords = [
            "certification",
            "compliance",
            "iso",
            "standard",
            "regulation",
        ]
        if any(kw in str(data).lower() for kw in compliance_keywords):
            score += 15

        # Sustainability bonus (max 10)
        sustainability_keywords = [
            "sustainable",
            "renewable",
            "conservation",
            "recycling",
            "green",
        ]
        if any(kw in str(data).lower() for kw in sustainability_keywords):
            score += 10

        score = min(score, 100.0)

        # Confidence is capped at 85 for rule-based scoring
        fields_present = sum(
            bool(f) for f in [environmental_aspect, health_aspect, gender_aspect]
        )
        confidence = 40.0 + (fields_present / 3) * 45.0

        logger.debug(
            "Environmental prediction (rule-based) — success=%.1f, confidence=%.1f",
            score,
            confidence,
        )
        return score, confidence
