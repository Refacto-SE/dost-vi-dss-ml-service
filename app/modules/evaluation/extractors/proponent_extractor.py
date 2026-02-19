"""
Proponent Extractor
Extracts proponent information from proposal documents
"""

import re
import logging
from typing import Optional
from .base_extractor import BaseExtractor
from app.modules.evaluation.dto import ProponentDto

logger = logging.getLogger(__name__)


class ProponentExtractor(BaseExtractor):
    """Extract proponent information from text"""

    # Regex patterns for extraction
    EMAIL_PATTERN = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
    PHONE_PATTERN = r"\b(?:\+63|63|0)9\d{9}\b"

    def extract(self, text: str) -> ProponentDto:
        """
        Extract proponent information from proposal text

        Args:
            text: The proposal text

        Returns:
            ProponentDto object with extracted information
        """
        return ProponentDto(
            name=self._extract_name(text),
            address=self._extract_address(text) or "Address not found",
            email=self._extract_email(text) or "no-email@example.com",
            contact_number=self._extract_phone(text) or "N/A",
        )

    def _extract_name(self, text: str) -> str:
        """
        Extract proponent name from text

        TODO: Implement proper name extraction logic
        Currently returns placeholder
        """
        # Look for common patterns like "Company Name:", "Organization:", etc.
        patterns = [
            r"name\s+of\s+firm[:\s]+([^\n]+)",
            r"company\s*name[:\s]+([^\n]+)",
            r"organization[:\s]+([^\n]+)",
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        logger.warning("Could not extract proponent name")
        return "Unknown Organization"

    def _extract_email(self, text: str) -> Optional[str]:
        """
        Extract email address from text

        Returns:
            Email address if found, None otherwise
        """
        match = re.search(self.EMAIL_PATTERN, text)
        if match:
            return match.group(0)

        logger.warning("Could not extract email address")
        return None

    def _extract_phone(self, text: str) -> Optional[str]:
        """
        Extract phone number from text

        Returns:
            Phone number if found, None otherwise
        """
        match = re.search(self.PHONE_PATTERN, text)
        if match:
            # Clean up the phone number
            phone = match.group(0)
            # Standardize format
            phone = re.sub(r"\s+", "-", phone.strip())
            return phone

        logger.warning("Could not extract phone number")
        return None

    def _extract_address(self, text: str) -> Optional[str]:
        """
        Extract address from text

        TODO: Implement proper address extraction logic
        Currently returns placeholder
        """
        # Look for address patterns
        patterns = [
            r"address[:\s]+([^\n]+)",
            r"location[:\s]+([^\n]+)",
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        logger.warning("Could not extract address")
        return None
