"""
Health Module - DTOs
Data Transfer Objects for health check endpoints
"""

from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime


class HealthCheckResponse(BaseModel):
    """Health check response model"""

    status: str = Field(..., description="Service status (ok, degraded, down)")
    timestamp: datetime = Field(
        default_factory=datetime.now, description="Response timestamp"
    )
    version: str = Field(..., description="Service version")
    uptime: Optional[float] = Field(None, description="Service uptime in seconds")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "status": "ok",
                "timestamp": "2026-01-30T10:00:00Z",
                "version": "0.1.1",
                "uptime": 3600.5,
            }
        }
    )
