from .base_extractor import BaseExtractor

import logging

logger = logging.getLogger(__name__)


class TotalWorkersExtractor(BaseExtractor):
    def extract(self, text: str) -> int:
        """Extract total workers from indirect/contract section"""
        words = text.split()
        token = "indirect/contract"
        max_workers = 0
        try:
            idx = words.index(token)
            for word in words[idx + 4 : idx + 12]:
                if word.isdigit():
                    max_workers = max(int(word), max_workers)
            return max_workers
        except (ValueError, IndexError) as e:
            logger.warning(f"Could not parse workers: {e}")
            return 0
