from .base_extractor import BaseExtractor
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class YearsOperatedExtractor(BaseExtractor):
    def extract(self, text: str) -> int:
        """Extract and calculate years operated from establishment year"""
        words = text.split()
        token = "established"

        try:
            idx = words.index(token)
            year_str = words[idx + 1]
            year_established = int(year_str)
            return datetime.now().year - year_established
        except (ValueError, IndexError) as e:
            logger.warning(f"Could not parse years operated: {e}")
            return 0
