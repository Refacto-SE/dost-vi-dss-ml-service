import re

CHECKMARK_VARIANTS = ["x", "X", "✓", "✗", "✘", "√", "/"]

# Build a regex for all checkmarks
CHECKMARK_REGEX = "[" + re.escape("".join(CHECKMARK_VARIANTS)) + "]"
