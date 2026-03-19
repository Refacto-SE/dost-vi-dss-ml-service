"""
Address Extractor
Extracts physical addresses from proposal documents
"""

import re
import logging
from typing import Optional
from titlecase import titlecase
from ..base_extractor import BaseExtractor

logger = logging.getLogger(__name__)


class AddressExtractor(BaseExtractor[Optional[str]]):
    """Extract address from text"""

    def extract(self, text: str) -> Optional[str]:
        """
        Extract address from proposal text

        Args:
            text: The proposal text (lowercase)

        Returns:
            Address if found, None otherwise
        """
        patterns = [
            r"address[:\s]+([^\n]+)",
            r"location[:\s]+([^\n]+)",
            r"office\s+address[:\s]+([^\n]+)",
            r"business\s+address[:\s]+([^\n]+)",
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                address = match.group(1).strip()
                # Basic validation - should be reasonable length and not look like a phone number
                if 5 < len(address) < 300 and not self.is_phone_number(address):
                    address = titlecase(address)
                    logger.info(f"Extracted address: {address}")
                    return address

        logger.warning("Could not extract address")
        return None
