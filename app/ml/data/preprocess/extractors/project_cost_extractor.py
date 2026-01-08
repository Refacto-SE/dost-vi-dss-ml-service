from .base_extractor import BaseExtractor

import logging

logger = logging.getLogger(__name__)


class ProjectCostExtractor(BaseExtractor):
    def extract(self, text: str) -> float:
        """Extract total project cost"""
        words = text.split()
        token = "cost:"
        max_cost = 0.0

        try:
            start_idx = words.index(token)
            # Search within 30 words after token
            for word in words[start_idx + 1 : start_idx + 31]:
                cleaned = self.clean_digits(word.replace(",", ""))
                if cleaned:
                    try:
                        cost = float(cleaned)
                        max_cost = max(max_cost, cost)
                    except ValueError:
                        continue
        except ValueError:
            logger.warning("Token 'cost:' not found")

        return max_cost
