"""
Schemas module - Pydantic models for request/response validation
"""

from .evaluation import (
    MLRequest,
    MLResponse,
    ExtractedProponent,
    ExtractedMetadata,
    SectionEvaluation,
    Explanation,
    Recommendation,
    AIAnalysisSummary,
)
from .health import HealthStatus, DetailedHealthStatus
from .feedback import FeedbackRequest, FeedbackResponse, FeedbackStats, SectionFeedback

__all__ = [
    # Evaluation
    "MLRequest",
    "MLResponse",
    "ExtractedProponent",
    "ExtractedMetadata",
    "SectionEvaluation",
    "Explanation",
    "Recommendation",
    "AIAnalysisSummary",
    # Health
    "HealthStatus",
    "DetailedHealthStatus",
    # Feedback
    "FeedbackRequest",
    "FeedbackResponse",
    "FeedbackStats",
    "SectionFeedback",
]
