from .base_extractor import BaseExtractor
import logging
import re

logger = logging.getLogger(__name__)


class IFundExtractor(BaseExtractor):
    def extract(self, text: str) -> float | None:
        """Extract SETUP/IFUND amount"""
        if not text:
            return None

        # Patterns to match: "SETUP", "IFUND", etc.
        ifund_patterns = [
            r"setup\s*:\s*(?:php\s*)?([0-9,]+(?:\.[0-9]{2})?)",
            r"i-?fund\s*:\s*(?:php\s*)?([0-9,]+(?:\.[0-9]{2})?)",
            r"i\s*fund\s*:\s*(?:php\s*)?([0-9,]+(?:\.[0-9]{2})?)",
            r"amount\s+requested\s*:\s*(?:php\s*)?([0-9,]+(?:\.[0-9]{2})?)",
            r"\bsetup\b\s*:\s*(?:php|p|₱)?\s*([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?)",
            r"\bi[-\s]?fund\b\s*:\s*(?:php|p|₱)?\s*([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?)",
            r"\bamount\s+requested\b\s*:\s*(?:php|p|₱)?\s*([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?)",
        ]

        max_ifund = None

        # Try each pattern
        for pattern in ifund_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                amount_str = match.group(1).replace(",", "")
                try:
                    amount = float(amount_str)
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
                    # Remove common currency symbols and commas
                    cleaned_word = self.clean_currency(word)
                    fallback_amount = self.extract_amount(cleaned_word)
                    if fallback_amount:
                        if max_ifund is None or fallback_amount > max_ifund:
                            max_ifund = fallback_amount

        return max_ifund
