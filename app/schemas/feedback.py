"""
Schemas for feedback endpoints
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class SectionFeedback(BaseModel):
    """Feedback for a specific section that is lacking"""

    section_name: str = Field(..., description="Name of the section")
    priority: str = Field(
        ...,
        pattern="^(HIGH|MEDIUM|LOW)$",
        description="Priority level: HIGH, MEDIUM, or LOW",
    )


class FeedbackRequest(BaseModel):
    """Request model for submitting feedback"""

    project_id: str
    evaluation_id: Optional[str] = None
    rating: int = Field(..., ge=1, le=5, description="Rating from 1 to 5")
    comment: Optional[str] = None
    feedback_type: str = Field(
        default="general", pattern="^(general|accuracy|usefulness|bug)$"
    )
    agree_with_evaluation: bool = Field(
        ..., description="Do you agree with the evaluation results?"
    )
    lacking_sections: Optional[List[SectionFeedback]] = Field(
        None,
        description="Sections that are lacking (required if disagree with evaluation)",
    )


class FeedbackResponse(BaseModel):
    """Response model for feedback submission"""

    feedback_id: str
    project_id: str
    status: str
    message: str
    timestamp: datetime


class FeedbackStats(BaseModel):
    """Statistics for feedback"""

    total_feedbacks: int
    average_rating: float
    feedback_by_type: dict
