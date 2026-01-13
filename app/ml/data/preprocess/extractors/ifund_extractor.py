from .base_extractor import BaseExtractor
import logging

logger = logging.getLogger(__name__)


class IfundExtractor(BaseExtractor):
    def extract(self, text: str) -> float:
        """Extract IFUND amount from requested section"""
        if not text:
            return 0.0

        tokens = ["requested:", "requested"]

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

        # Search for the first valid number in the next 20 words
        for i, word in enumerate(text_after_token[1:21], start=1):
            # Use regex to extract numeric value
            amount = self.extract_amount(word)
            if amount is not None:
                logger.debug(
                    f"Found IFUND amount: {amount} at position {i} after token"
                )
                return amount

        logger.warning("No valid numeric value found after 'requested' token")
        return 0.0
