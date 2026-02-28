"""
Email Extractor
Extracts email addresses from proposal documents
"""

import re
import logging
from typing import Optional
from ..base_extractor import BaseExtractor

logger = logging.getLogger(__name__)


class EmailExtractor(BaseExtractor[Optional[str]]):
    """Extract email address from text"""

    EMAIL_PATTERN = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"

    def extract(self, text: str) -> Optional[str]:
        """
        Extract email address from proposal text

        Args:
            text: The proposal text

        Returns:
            Email address if found, None otherwise
        """
        match = re.search(self.EMAIL_PATTERN, text)
        if match:
            email = match.group(0)
            logger.info(f"Extracted email: {email}")
            return email

        logger.warning("Could not extract email address")
        return None
