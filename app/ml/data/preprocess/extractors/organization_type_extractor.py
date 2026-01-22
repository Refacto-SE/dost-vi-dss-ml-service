from .base_extractor import BaseExtractor
from .utils import checkmarks_regex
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
            (rf"{checkmarks_regex}\s*singl\w{{0,2}}\b", "single"),
            (rf"{checkmarks_regex}\s*partnershi\w{{0,2}}\b", "partnership"),
            (rf"{checkmarks_regex}\s*cooperativ\w{{0,2}}\b", "cooperative"),
            (rf"{checkmarks_regex}\s*corporatio\w{{0,2}}\b", "corporation"),
        ]

        for pattern, org_type in patterns:
            if re.search(pattern, text):
                return org_type

        return None
