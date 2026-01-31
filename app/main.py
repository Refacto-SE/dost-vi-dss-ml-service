from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.modules import (
    health_router,
    evaluation_router,
    recommendation_router,
    feedback_router,
)
from app.common.interceptors.logging_interceptor import LoggingInterceptor

app = FastAPI(
    title="DOST VI DSS ML Service",
    version="0.2.0",
    description="ML Service for Decision Support System - Project Evaluation & Recommendations",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add logging interceptor
app.add_middleware(LoggingInterceptor)

# Register module routers
app.include_router(health_router, prefix="", tags=["Health"])
app.include_router(evaluation_router, prefix="/api", tags=["Evaluation"])
app.include_router(recommendation_router, prefix="/api", tags=["Recommendations"])
app.include_router(feedback_router, prefix="/api", tags=["Feedback"])


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "DOST VI DSS ML Service is running",
        "version": "0.2.0",
        "docs": "/docs",
        "redoc": "/redoc",
    }
