"""
File management utilities
"""

import os
import tempfile
import logging
from typing import IO

logger = logging.getLogger(__name__)


def create_temp_file(document_bytes: bytes) -> tuple[str, IO[bytes]]:
    """
    Create a temporary file from document bytes.

    Args:
        document_bytes: PDF file bytes

    Returns:
        Tuple of (temp_file_path, temp_file_object)
    """
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf", mode="wb")
    temp_file.write(document_bytes)
    temp_file.close()
    return temp_file.name, temp_file


def cleanup_temp_file(temp_file_path: str | os.PathLike | None) -> None:
    """
    Clean up a temporary file.

    Args:
        temp_file_path: The path to the temporary file
    """
    if temp_file_path:
        try:
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
        except Exception as e:
            logger.warning(f"Failed to delete temp file {temp_file_path}: {e}")
