from ..base_extractor import BaseExtractor
from ..utils import CHECKMARK_REGEX
import re
import logging

logger = logging.getLogger(__name__)


class EnterpriseTypeExtractor(BaseExtractor):
    """Extract enterprise type from checkmark-based choices"""

    def extract(self, text: str) -> str | None:
        """Extract enterprise size: micro, small, medium"""

        if not text:
            return None

        patterns = [
            (rf"{CHECKMARK_REGEX}\s*micr\w{{0,1}}\b", "micro"),
            (rf"{CHECKMARK_REGEX}\s*smal\w{{0,1}}\b", "small"),
            (rf"{CHECKMARK_REGEX}\s*mediu\w{{0,1}}\b", "medium"),
        ]

        for pattern, size in patterns:
            if re.search(pattern, text):
                return size

        return None
