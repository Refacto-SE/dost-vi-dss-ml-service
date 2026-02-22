"""
ML module configuration
Handles ML-specific settings including data paths
"""

from pathlib import Path
from pydantic_settings import BaseSettings


class MLSettings(BaseSettings):
    """
    ML-specific settings
    Handles data paths and ML configurations
    """

    # Data Paths
    data_root_dir: Path = Path(__file__).resolve().parents[0] / "data"
    test_data_subdir: str = "test"

    @property
    def csv_dir(self) -> Path:
        """Directory for all CSV outputs"""
        return self.data_root_dir / "csvs"

    @property
    def raw_data_dir(self) -> Path:
        """Directory for raw data files"""
        return self.data_root_dir / "raw" / "test"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"


# Global ML settings instance
ml_settings = MLSettings()
