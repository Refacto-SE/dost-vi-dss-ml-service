"""
Schemas for health check endpoints
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class HealthStatus(BaseModel):
    """Health status response"""

    status: str  # "ok", "degraded", "down"
    timestamp: datetime
    version: str
    uptime_seconds: Optional[float] = None
