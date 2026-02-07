"""
Feedback Module - DTOs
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
    """Request for submitting feedback"""

    project_id: str = Field(..., description="Project identifier")
    user_id: Optional[str] = Field(None, description="User identifier")
    rating: int = Field(..., ge=1, le=5, description="Rating (1-5)")
    comments: Optional[str] = Field(None, description="User comments")
    evaluation_helpful: bool = Field(..., description="Was the evaluation helpful?")
    agree_with_evaluation: bool = Field(
        ..., description="Do you agree with the evaluation results?"
    )
    lacking_sections: Optional[List[SectionFeedback]] = Field(
        None,
        description="Sections that are lacking (required if disagree with evaluation)",
    )


class FeedbackResponse(BaseModel):
    """Response after submitting feedback"""

    feedback_id: str = Field(..., description="Unique feedback identifier")
    project_id: str
    submitted_at: datetime = Field(default_factory=datetime.now)
    status: str = Field(default="received", description="Feedback status")


__all__ = ["SectionFeedback", "FeedbackRequest", "FeedbackResponse"]
