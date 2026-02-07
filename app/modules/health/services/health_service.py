"""
Health Service
Business logic for health checks
"""

import time
from typing import Dict
from datetime import datetime


class HealthService:
    """
    Health service - handles health check logic
    Similar to NestJS service with @Injectable()
    """

    def __init__(self):
        self.start_time = time.time()

    def get_health_status(self) -> dict:
        """
        Get basic health status

        Returns:
            dict: Health status information
        """
        return {
            "status": "ok",
            "timestamp": datetime.now(),
            "version": "0.1.1",
            "uptime": self._get_uptime(),
        }

    def _get_uptime(self) -> float:
        """Calculate service uptime in seconds"""
        return time.time() - self.start_time

    def _check_api(self) -> Dict[str, str]:
        """Check API health"""
        return {"status": "ok", "message": "API is responsive"}


# Singleton instance
health_service = HealthService()
