from .base_extractor import BaseExtractor


class ChoicesExtractor(BaseExtractor):
    """Extract words after checkmarks"""

    CHECKMARK_VARIANTS = [
        "x",
        "X",
        "✓",
        "✗",
        "✘",
        "√",
        "/",
    ]

    def extract(self, text: str, token: str = "x") -> list[str]:
        """Extract words following checkmark tokens"""
        if not text:
            return []

        words = text.split()
        choices = []

        for i, word in enumerate(words):
            if (word == token or word in self.CHECKMARK_VARIANTS) and i + 1 < len(
                words
            ):
                choices.append(words[i + 1])

        return choices
