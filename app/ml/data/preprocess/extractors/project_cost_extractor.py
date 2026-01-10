from .base_extractor import BaseExtractor

import logging

logger = logging.getLogger(__name__)


class ProjectCostExtractor(BaseExtractor):
    def extract(self, text: str) -> float:
        """Extract total project cost"""
        if not text:
            return 0.0

        tokens = ["cost:", "costs:", "cost"]

        # Find the position of the token in the text
        token_pos = -1
        for token in tokens:
            token_pos = text.find(token)
            if token_pos != -1:
                break

        if token_pos == -1:
            logger.warning(f"None of the tokens {tokens} found in text")
            return 0.0

        # Extract text after the token
        text_after_token = text[token_pos:].split()
        max_cost = 0.0

        # Search for the highest valid number in the next 30 words
        for i, word in enumerate(text_after_token[1:31], start=1):
            # Regex to extract numeric value
            amount = self.extract_amount(word)
            if amount is not None:
                max_cost = max(max_cost, amount)
                logger.debug(
                    f"Found project cost: {amount} at position {i} after token"
                )

        if max_cost == 0.0:
            logger.warning("No valid numeric value found after 'cost' token")

        return max_cost
