"""
Health Module - DTOs
Data Transfer Objects for health check endpoints
"""

from pydantic import BaseModel, Field
from typing import Dict, Optional
from datetime import datetime


class HealthCheckResponse(BaseModel):
    """Health check response model"""

    status: str = Field(..., description="Service status (ok, degraded, down)")
    timestamp: datetime = Field(
        default_factory=datetime.now, description="Response timestamp"
    )
    version: str = Field(..., description="Service version")
    uptime: Optional[float] = Field(None, description="Service uptime in seconds")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "ok",
                "timestamp": "2026-01-30T10:00:00Z",
                "version": "0.1.1",
                "uptime": 3600.5,
            }
        }


class DetailedHealthResponse(BaseModel):
    """Detailed health check response"""

    status: str = Field(..., description="Overall service status")
    timestamp: datetime = Field(default_factory=datetime.now)
    version: str
    uptime: Optional[float] = None
    checks: Dict[str, dict] = Field(
        default_factory=dict, description="Individual health checks"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "status": "ok",
                "timestamp": "2026-01-30T10:00:00Z",
                "version": "0.1.1",
                "uptime": 3600.5,
                "checks": {
                    "database": {"status": "ok", "response_time": "5ms"},
                    "ml_model": {"status": "ok", "loaded": True},
                    "storage": {"status": "ok", "available_space": "100GB"},
                },
            }
        }
