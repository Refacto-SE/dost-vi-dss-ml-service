from .base_extractor import BaseExtractor

import logging

logger = logging.getLogger(__name__)


class IfundExtractor(BaseExtractor):
    def extract(self, text: str) -> float:
        """Extract IFUND amount from requested section"""
        words = text.split()
        token = "requested:"

        try:
            idx = words.index(token)
            ifund_str = words[idx + 2].replace(",", "")
            ifund_str = self.clean_digits(ifund_str)
            return float(ifund_str)
        except (ValueError, IndexError) as e:
            logger.error(f"Cannot get IFUND: {e}")
            return 0.0
