from .base_extractor import BaseExtractor
from .utils import checkmarks_regex
import re
import logging

logger = logging.getLogger(__name__)


class ProfitStatusExtractor(BaseExtractor):
    """Extract profit status from checkmark-based choices"""

    def extract(self, text: str) -> str | None:
        """Extract profit status: profit or non-profit"""
        if not text:
            return None

        # Check for non-profit
        if re.search(rf"{checkmarks_regex}\s*non[\s-]?profi\w{0, 1}\b", text):
            return "non-profit"

        # Check for profit
        if re.search(rf"{checkmarks_regex}\s*profi\w{0, 1}\b", text):
            return "profit"

        return None
