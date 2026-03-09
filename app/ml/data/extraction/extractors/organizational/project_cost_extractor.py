from ..base_extractor import BaseExtractor
import logging
import re

logger = logging.getLogger(__name__)


class ProjectCostExtractor(BaseExtractor):
    def extract(self, text: str) -> float | None:
        """Extract total project cost.

        Handles two layout variants:
        1. Inline  – ``project cost : (Php #,###,#00.00)``
        2. Wrapped – the numeric ``(Php X)`` appears on the *next line* after
           the label, separated by word-spelled-out amount text, e.g.::

               PROJECT COST  :  Four Million ... &
               00/100 Pesos Only (Php #,###,#00.00)
        """
        if not text:
            return None

        # --- Primary patterns (inline numeric value) ---
        # re.DOTALL lets \s+ span newlines so the parenthesised amount on the
        # next line is still captured.
        cost_patterns = [
            # (Php X,XXX.XX) immediately or on next line after label
            r"project\s+cost\s*:[^\(]{0,300}\(php\s*([1-9]\d{0,2}(?:,\d{3})*(?:\.\d{2})?)\)",
            r"total\s+(?:project\s+)?cost\s*:[^\(]{0,300}\(php\s*([1-9]\d{0,2}(?:,\d{3})*(?:\.\d{2})?)\)",
            # Inline numeric (no parentheses / no word-spelled amount)
            r"project\s+cost\s*:\s*(?:php\s*)?([1-9]\d{0,2}(?:,\d{3})*(?:\.\d{2})?)",
            r"total\s+(?:project\s+)?cost\s*:\s*(?:php\s*)?([1-9]\d{0,2}(?:,\d{3})*(?:\.\d{2})?)",
            r"cost\s*:\s*(?:php\s*)?([1-9]\d{0,2}(?:,\d{3})*(?:\.\d{2})?)",
        ]

        max_cost = None

        for pattern in cost_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE | re.DOTALL)
            for match in matches:
                amount_str = match.group(1).replace(",", "")
                try:
                    amount = float(amount_str)
                    if max_cost is None or amount > max_cost:
                        max_cost = amount
                except ValueError:
                    continue

        # --- Fallback: token-based scan ---
        if max_cost is None:
            tokens = ["cost:", "costs:", "cost"]
            token_pos = -1
            for token in tokens:
                token_pos = text.find(token)
                if token_pos != -1:
                    break

            if token_pos != -1:
                text_after_token = text[token_pos:].split()
                for word in text_after_token[1:31]:
                    cleaned_word = self.clean_currency(word)
                    fallback_amount = self.extract_amount(cleaned_word)
                    if fallback_amount:
                        if max_cost is None or fallback_amount > max_cost:
                            max_cost = fallback_amount

        return max_cost
