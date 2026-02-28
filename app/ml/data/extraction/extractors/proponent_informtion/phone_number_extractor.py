"""
Phone Number Extractor
Extracts phone numbers from proposal documents
"""

import re
import logging
from typing import Optional
from ..base_extractor import BaseExtractor

logger = logging.getLogger(__name__)


class PhoneNumberExtractor(BaseExtractor[Optional[str]]):
    """Extract phone number from text"""

    PHONE_PATTERN = r"\b(?:\+63|63|0)9\d{9}\b"

    def extract(self, text: str) -> Optional[str]:
        """
        Extract phone number from proposal text

        Args:
            text: The proposal text

        Returns:
            Phone number if found, None otherwise
        """
        match = re.search(self.PHONE_PATTERN, text)
        if match:
            phone = match.group(0)
            # Clean up and standardize format
            phone = re.sub(r"\s+", "-", phone.strip())
            logger.info(f"Extracted phone number: {phone}")
            return phone

        logger.warning("Could not extract phone number")
        return None
