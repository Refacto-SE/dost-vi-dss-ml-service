from .base_extractor import BaseExtractor
from .utils import checkmarks_regex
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
            (rf"{checkmarks_regex}\s*micr\w{{0,1}}\b", "micro"),
            (rf"{checkmarks_regex}\s*smal\w{{0,1}}\b", "small"),
            (rf"{checkmarks_regex}\s*mediu\w{{0,1}}\b", "medium"),
        ]

        for pattern, size in patterns:
            if re.search(pattern, text):
                return size

        return None
