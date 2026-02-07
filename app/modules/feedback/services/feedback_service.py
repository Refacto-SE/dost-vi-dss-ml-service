"""
Feedback Service
Handles user feedback collection
"""

import uuid
from datetime import datetime
from typing import Optional, List
from app.modules.feedback.dto import SectionFeedback


class FeedbackService:
    """
    Feedback service
    """

    async def submit_feedback(
        self,
        project_id: str,
        user_id: str,
        rating: int,
        comments: str,
        evaluation_helpful: bool,
        agree_with_evaluation: bool,
        lacking_sections: Optional[List[SectionFeedback]] = None,
    ) -> dict:
        """
        Submit user feedback

        TODO: Implement database storage
        """
        feedback_id = str(uuid.uuid4())

        # TODO: Store in database
        # TODO: If not agree_with_evaluation, validate that lacking_sections is provided

        return {
            "feedback_id": feedback_id,
            "project_id": project_id,
            "submitted_at": datetime.now(),
            "status": "received",
        }


# Singleton instance
feedback_service = FeedbackService()
