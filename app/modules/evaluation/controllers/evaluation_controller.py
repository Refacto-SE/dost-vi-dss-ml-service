"""
Evaluation Controller
Handles project evaluation endpoints
"""

from fastapi import APIRouter, Depends
from app.modules.evaluation.dto import EvaluationRequest, MLResponseDto
from app.common.guards.auth_guard import verify_auth_key
from app.modules.evaluation.services.evaluation_service import evaluation_service

router = APIRouter()


@router.post(
    "/evaluate",
    response_model=MLResponseDto,
    summary="Evaluate Project",
    description="Evaluate a project proposal and TNA document, extract metadata, and provide recommendations",
    dependencies=[Depends(verify_auth_key)],
)
async def evaluate_project(request: EvaluationRequest) -> MLResponseDto:
    """
    Main evaluation endpoint

    Processes project documents and returns:
    - Extracted proponent information
    - Extracted project metadata
    - Section-by-section evaluation
    - Overall success score
    - Recommendations

    Args:
        request: EvaluationRequest containing project documents

    Returns:
        MLResponseDto: Complete evaluation results
    """
    result = await evaluation_service.evaluate_project(
        proposal_content=request.project_proposal_content,
        tna_content=request.tna_content,
    )

    return MLResponseDto(**result)
