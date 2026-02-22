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
        """Extract SETUP/IFUND amount.

        Handles two layout variants:
        1. Inline  – ``amount requested : (Php 1,163,000.00)``
        2. Wrapped – the numeric ``(Php X)`` appears on the *next line* after
           the label, separated by word-spelled-out amount text, e.g.::

               AMOUNT REQUESTED  :  One Million One Hundred ... &
               00/100 Pesos Only (Php 1,163,000.00)
        """
        if not text:
            return None

        # --- Primary patterns ---
        # Each pattern first tries to find a parenthesised (Php X,XXX.XX) that
        # may appear up to ~300 characters after the label (spanning newlines).
        # The [^\(]{0,300} portion skips the word-spelled-out text before the
        # parenthesised numeric form.
        ifund_patterns = [
            # Parenthesised amount (possibly on next line)
            r"\bsetup\b\s*:[^\(]{0,300}\(php\s*([1-9]\d{0,2}(?:,\d{3})*(?:\.\d{2})?)\)",
            r"\bi[-\s]?fund\b\s*:[^\(]{0,300}\(php\s*([1-9]\d{0,2}(?:,\d{3})*(?:\.\d{2})?)\)",
            r"\bamount\s+requested\b\s*:[^\(]{0,300}\(php\s*([1-9]\d{0,2}(?:,\d{3})*(?:\.\d{2})?)\)",
            # Inline numeric (no word-spelled amount, no parentheses)
            r"\bsetup\b\s*:\s*\(?(?:php\s*|p\s*|₱\s*)?([1-9]\d{0,2}(?:,\d{3})*(?:\.\d{2})?)\)?",
            r"\bi[-\s]?fund\b\s*:\s*\(?(?:php\s*|p\s*|₱\s*)?([1-9]\d{0,2}(?:,\d{3})*(?:\.\d{2})?)\)?",
            r"\bamount\s+requested\b\s*:\s*\(?(?:php\s*|p\s*|₱\s*)?([1-9]\d{0,2}(?:,\d{3})*(?:\.\d{2})?)\)?",
        ]

        max_ifund = None

        for pattern in ifund_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE | re.DOTALL)
            for match in matches:
                amount_str = match.group(1).replace(",", "")

                if self.is_phone_number(amount_str):
                    logger.debug(f"Skipping phone number-like value: {amount_str}")
                    continue

                try:
                    amount = float(amount_str)

                    if not self._is_valid_amount(amount):
                        logger.debug(f"Skipping out-of-range amount: {amount}")
                        continue

                    if max_ifund is None or amount > max_ifund:
                        max_ifund = amount
                except ValueError:
                    continue

        # --- Fallback: token-based scan ---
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
                    if self.is_phone_number(word):
                        logger.debug(f"Skipping phone number in fallback: {word}")
                        continue

                    cleaned_word = self.clean_currency(word)
                    fallback_amount = self.extract_amount(cleaned_word)

                    if fallback_amount and self._is_valid_amount(fallback_amount):
                        if max_ifund is None or fallback_amount > max_ifund:
                            max_ifund = fallback_amount

        return max_ifund
