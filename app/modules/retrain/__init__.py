"""
Retrain module.

Exposes the POST /retrain endpoint for appending labeled records
to train.csv and triggering a full model re-training run.
"""

from app.modules.retrain.router import router

__all__ = ["router"]
