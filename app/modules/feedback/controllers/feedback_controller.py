"""
Feedback Controller
"""

from fastapi import APIRouter, Depends
from app.modules.feedback.dto import FeedbackRequest, FeedbackResponse
from app.modules.feedback.services.feedback_service import feedback_service
from app.common.guards.auth_guard import verify_auth_key

router = APIRouter()


@router.post(
    "/feedback",
    response_model=FeedbackResponse,
    summary="Submit Feedback",
    description="Submit feedback on project evaluation",
    dependencies=[Depends(verify_auth_key)],
)
async def submit_feedback(request: FeedbackRequest) -> FeedbackResponse:
    """Submit user feedback"""
    result = await feedback_service.submit_feedback(
        project_id=request.project_id,
        user_id=request.user_id or "anonymous",
        rating=request.rating,
        comments=request.comments or "",
        evaluation_helpful=request.evaluation_helpful,
        agree_with_evaluation=request.agree_with_evaluation,
        lacking_sections=request.lacking_sections,
    )
    return FeedbackResponse(**result)
