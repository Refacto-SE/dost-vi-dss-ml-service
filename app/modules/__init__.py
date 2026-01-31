"""
Application Modules
"""

from app.modules.health import router as health_router
from app.modules.evaluation import router as evaluation_router
from app.modules.recommendation import router as recommendation_router
from app.modules.feedback import router as feedback_router


__all__ = [
    "health_router",
    "evaluation_router",
    "recommendation_router",
    "feedback_router",
]
