"""Device detection and management for PyTorch models."""

import logging
import torch

logger = logging.getLogger(__name__)


class DeviceManager:
    """Manages device selection for PyTorch models."""

    @staticmethod
    def get_device() -> str:
        """Auto-detect best available device.

        Returns:
            Device string ('cuda', 'mps', or 'cpu')
        """
        if torch.cuda.is_available():
            device = "cuda"
            logger.info(f"CUDA available: {torch.cuda.get_device_name(0)}")
        elif torch.backends.mps.is_available():
            device = "mps"
            logger.info("Apple MPS available")
        else:
            device = "cpu"
            logger.info("Using CPU")

        return device

    @staticmethod
    def get_device_info() -> dict:
        """Get detailed device information.

        Returns:
            Dictionary with device details
        """
        info: dict = {
            "cuda_available": torch.cuda.is_available(),
            "mps_available": torch.backends.mps.is_available(),
            "device_count": torch.cuda.device_count()
            if torch.cuda.is_available()
            else 0,
        }

        if torch.cuda.is_available():
            info["cuda_device_name"] = torch.cuda.get_device_name(0)
            info["cuda_version"] = torch.version.cuda

        return info

    @staticmethod
    def log_device_info() -> None:
        """Log detailed device information."""
        info = DeviceManager.get_device_info()
        logger.info("Device Information:")
        for key, value in info.items():
            logger.info(f"  {key}: {value}")
