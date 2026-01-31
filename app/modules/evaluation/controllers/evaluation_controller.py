"""
Evaluation Controller
Handles project evaluation endpoints
"""

from fastapi import APIRouter, Depends
from app.modules.evaluation.dto import EvaluationRequest, EvaluationResponse
from app.common.guards.auth_guard import verify_auth_key
from app.modules.evaluation.services.mocked_response import generate_mocked_evaluation

router = APIRouter()


@router.post(
    "/evaluate",
    response_model=EvaluationResponse,
    summary="Evaluate Project",
    description="Evaluate a project proposal and TNA document, extract metadata, and provide recommendations",
    dependencies=[Depends(verify_auth_key)],
)
async def evaluate_project(request: EvaluationRequest) -> EvaluationResponse:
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
        EvaluationResponse: Complete evaluation results
    """
    result = generate_mocked_evaluation(project_id="PROJ-123")
    # result = await evaluation_service.evaluate_project(
    #     project_id=request.project_id,
    #     proposal_content=request.project_proposal_content,
    #     tna_content=request.tna_content,
    #     proposal_filename=request.project_proposal_filename,
    #     tna_filename=request.tna_filename,
    #     proposal_filetype=request.project_proposal_filetype,
    #     tna_filetype=request.tna_filetype
    # )

    return EvaluationResponse(**result)
