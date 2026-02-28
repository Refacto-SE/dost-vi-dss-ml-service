from ..base_extractor import BaseExtractor
from ..utils import CHECKMARK_REGEX
import re
import logging

logger = logging.getLogger(__name__)


class OrganizationTypeExtractor(BaseExtractor):
    """Extract organization type from checkmark-based choices"""

    def extract(self, text: str) -> str | None:
        """Extract organization type: single, partnership, cooperative, corporation"""
        if not text:
            return None

        # Pattern: checkmark followed by organization type (allowing for OCR errors)
        patterns = [
            (rf"{CHECKMARK_REGEX}\s*singl\w{{0,2}}\b", "single"),
            (rf"{CHECKMARK_REGEX}\s*partnershi\w{{0,2}}\b", "partnership"),
            (rf"{CHECKMARK_REGEX}\s*cooperativ\w{{0,2}}\b", "cooperative"),
            (rf"{CHECKMARK_REGEX}\s*corporatio\w{{0,2}}\b", "corporation"),
        ]

        for pattern, org_type in patterns:
            if re.search(pattern, text):
                return org_type

        return None
