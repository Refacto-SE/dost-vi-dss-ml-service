"""
Schemas for health check endpoints
"""

from pydantic import BaseModel
from typing import Dict, Optional
from datetime import datetime


class HealthStatus(BaseModel):
    """Health status response"""

    status: str  # "ok", "degraded", "down"
    timestamp: datetime
    version: str
    uptime_seconds: Optional[float] = None


class DetailedHealthStatus(BaseModel):
    """Detailed health status with component information"""

    status: str
    timestamp: datetime
    version: str
    uptime_seconds: Optional[float] = None
    components: Dict[
        str, dict
    ]  # e.g., {"database": {"status": "ok"}, "ml_model": {"status": "ok"}}
    system_info: Optional[Dict[str, str]] = None
