"""
Health Controller
Handles health check endpoints
"""

from fastapi import APIRouter
from app.modules.health.dto import HealthCheckResponse
from app.modules.health.services.health_service import health_service

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthCheckResponse,
    summary="Health Check",
    description="Basic health check endpoint to verify service is running",
)
async def health_check() -> HealthCheckResponse:
    """
    Health check endpoint

    Returns:
        HealthCheckResponse: Service health status
    """
    status = health_service.get_health_status()
    return HealthCheckResponse(**status)
