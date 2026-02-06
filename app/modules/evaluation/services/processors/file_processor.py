"""
File Processor
Handles file decoding and validation
"""

import base64
import binascii
import logging
from typing import Tuple
from app.common.exceptions.http_exceptions import BadRequestException

logger = logging.getLogger(__name__)


class FileProcessor:
    """Processor for file operations"""

    @staticmethod
    def decode_files(proposal_content: str, tna_content: str) -> Tuple[bytes, bytes]:
        """
        Decode base64 encoded files with validation

        Args:
            proposal_content: Base64 encoded proposal document
            tna_content: Base64 encoded TNA document

        Returns:
            Tuple of (proposal_bytes, tna_bytes)

        Raises:
            BadRequestException: If decoding fails or input is malformed
        """
        try:
            proposal_bytes = base64.b64decode(proposal_content, validate=True)
            tna_bytes = base64.b64decode(tna_content, validate=True)
            logger.info("Successfully decoded proposal and TNA files")
            return proposal_bytes, tna_bytes
        except binascii.Error as e:
            logger.warning(f"Invalid base64 encoding in uploaded files: {e}")
            raise BadRequestException(
                "Invalid file encoding. Please ensure files are properly base64 encoded."
            )
        except Exception as e:
            # Catch any other unexpected errors without exposing internal details
            logger.error(f"Unexpected error during file decoding: {e}", exc_info=True)
            raise BadRequestException(
                "Failed to process uploaded files. Please verify the file format and try again."
            )
