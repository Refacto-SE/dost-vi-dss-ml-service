from ..base_extractor import BaseExtractor
import logging
import re

logger = logging.getLogger(__name__)


class IFundExtractor(BaseExtractor):
    # Reasonable IFUND amount range (in PHP)
    MIN_VALID_AMOUNT = 10_000.0
    MAX_VALID_AMOUNT = 500_000_000.0

    def _is_valid_amount(self, amount: float) -> bool:
        """Validate if amount is within reasonable IFUND range"""
        return self.MIN_VALID_AMOUNT <= amount <= self.MAX_VALID_AMOUNT

    def extract(self, text: str) -> float | None:
        """Extract SETUP/IFUND amount"""
        if not text:
            return None

        # Patterns to match: "SETUP", "IFUND", "AMOUNT REQUESTED", etc.
        # Handles variations: PHP, P, ₱ or no currency symbol
        # Improved to require word boundaries and avoid long digit sequences
        ifund_patterns = [
            r"\bsetup\b\s*:\s*\(?(?:php\s*|p\s*|₱\s*)?([1-9]\d{0,2}(?:,\d{3})*(?:\.\d{2})?)\)?",
            r"\bi[-\s]?fund\b\s*:\s*\(?(?:php\s*|p\s*|₱\s*)?([1-9]\d{0,2}(?:,\d{3})*(?:\.\d{2})?)\)?",
            r"\bamount\s+requested\b\s*:\s*\(?(?:php\s*|p\s*|₱\s*)?([1-9]\d{0,2}(?:,\d{3})*(?:\.\d{2})?)\)?",
        ]

        max_ifund = None

        # Try each pattern
        for pattern in ifund_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                amount_str = match.group(1).replace(",", "")

                # Skip if it looks like a phone number
                if self.is_phone_number(amount_str):
                    logger.debug(f"Skipping phone number-like value: {amount_str}")
                    continue

                try:
                    amount = float(amount_str)

                    # Validate amount is in reasonable range
                    if not self._is_valid_amount(amount):
                        logger.debug(f"Skipping out-of-range amount: {amount}")
                        continue

                    # Update max_ifund if this is higher
                    if max_ifund is None or amount > max_ifund:
                        max_ifund = amount
                except ValueError:
                    continue

        # Fallback to original logic if no regex matches
        if max_ifund is None:
            tokens = ["setup:", "setup", "ifund:", "ifund", "i-fund:", "i-fund", "fund"]
            token_pos = -1
            for token in tokens:
                token_pos = text.lower().find(token)
                if token_pos != -1:
                    break

            if token_pos != -1:
                text_after_token = text[token_pos:].split()
                for word in text_after_token[1:31]:
                    # Skip if word looks like a phone number
                    if self.is_phone_number(word):
                        logger.debug(f"Skipping phone number in fallback: {word}")
                        continue

                    # Remove common currency symbols and commas
                    cleaned_word = self.clean_currency(word)
                    fallback_amount = self.extract_amount(cleaned_word)

                    if fallback_amount and self._is_valid_amount(fallback_amount):
                        if max_ifund is None or fallback_amount > max_ifund:
                            max_ifund = fallback_amount

        return max_ifund
