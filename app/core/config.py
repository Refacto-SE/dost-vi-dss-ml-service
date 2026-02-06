"""
Core configuration module
Handles application settings using Pydantic BaseSettings
"""

from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """
    Application settings
    Loads from environment variables with optional .env file) using field names
    """

    # API Configuration
    app_name: str = "DOST VI DSS ML Service"
    app_version: str = "0.2.1"
    debug: bool = False

    # API Keys and Security
    ML_SERVICE_AUTH_KEY: Optional[str] = None

    # CORS
    cors_origins: list = ["*"]

    # ML Model Configuration
    model_path: str = "trained_models/"
    max_file_size_mb: int = 50

    # File Processing
    allowed_file_types: list = ["pdf", "docx"]

    # Logging
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"  # Ignore extra environment variables


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance
    Uses LRU cache to avoid recreating settings on every call
    """
    return Settings()


# Global settings instance
settings = get_settings()
