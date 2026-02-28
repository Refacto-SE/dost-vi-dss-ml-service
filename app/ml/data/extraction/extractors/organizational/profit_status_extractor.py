from ..base_extractor import BaseExtractor
from ..utils import CHECKMARK_REGEX
import re
import logging

logger = logging.getLogger(__name__)


class ProfitStatusExtractor(BaseExtractor):
    """Extract profit status from checkmark-based choices"""

    def extract(self, text: str) -> str | None:
        if not text:
            return None

        # Non-profit (must be checked first)
        if re.search(rf"{CHECKMARK_REGEX}\s*non[\s-]?profit\b", text):
            return "non-profit"

        # Profit (explicit word boundary)
        if re.search(
            rf"{CHECKMARK_REGEX}\s*profit\b",
            text,
        ):
            return "profit"

        return None
