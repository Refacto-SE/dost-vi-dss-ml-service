"""
File Processor
Handles file decoding and validation
"""

import base64
import logging
from typing import Tuple
from app.common.exceptions.http_exceptions import BadRequestException

logger = logging.getLogger(__name__)


class FileProcessor:
    """Processor for file operations"""

    @staticmethod
    def decode_files(proposal_content: str, tna_content: str) -> Tuple[bytes, bytes]:
        """
        Decode base64 encoded files

        Args:
            proposal_content: Base64 encoded proposal document
            tna_content: Base64 encoded TNA document

        Returns:
            Tuple of (proposal_bytes, tna_bytes)

        Raises:
            BadRequestException: If decoding fails
        """
        try:
            proposal_bytes = base64.b64decode(proposal_content)
            tna_bytes = base64.b64decode(tna_content)
            logger.info("Successfully decoded proposal and TNA files")
            return proposal_bytes, tna_bytes
        except Exception as e:
            logger.error(f"Failed to decode files: {e}", exc_info=True)
            raise BadRequestException(f"Failed to decode files: {str(e)}")
