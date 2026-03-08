from ..base_extractor import BaseExtractor
import logging
import re

logger = logging.getLogger(__name__)


class ProjectCostExtractor(BaseExtractor):
    def extract(self, text: str) -> float | None:
        """Extract total project cost"""
        if not text:
            return None

        # Patterns to match: "Project Cost", "Total Cost", etc.
        cost_patterns = [
            r"project\s+cost\s*:\s*(?:php\s*)?([0-9,]+(?:\.[0-9]{2})?)",
            r"total\s+(?:project\s+)?cost\s*:\s*(?:php\s*)?([0-9,]+(?:\.[0-9]{2})?)",
            r"cost\s*:\s*(?:php\s*)?([0-9,]+(?:\.[0-9]{2})?)",
        ]

        max_cost = None

        # Try each pattern
        for pattern in cost_patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                amount_str = match.group(1).replace(",", "")
                try:
                    amount = float(amount_str)
                    # Update max_cost if this is higher
                    if max_cost is None or amount > max_cost:
                        max_cost = amount
                except ValueError:
                    continue

        # Fallback to original logic if no regex matches
        if max_cost is None:
            tokens = ["cost:", "costs:", "cost"]
            token_pos = -1
            for token in tokens:
                token_pos = text.find(token)
                if token_pos != -1:
                    break

            if token_pos != -1:
                text_after_token = text[token_pos:].split()
                for i, word in enumerate(text_after_token[1:31], start=1):
                    # Remove common currency symbols and commas
                    cleaned_word = self.clean_currency(word)
                    fallback_amount = self.extract_amount(cleaned_word)
                    if fallback_amount:
                        if max_cost is None or fallback_amount > max_cost:
                            max_cost = fallback_amount

        return max_cost
