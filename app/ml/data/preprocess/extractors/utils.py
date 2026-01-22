import re

CHECKMARK_VARIANTS = ["x", "X", "✓", "✗", "✘", "√", "/"]

# Build a regex for all checkmarks
checkmarks_regex = "[" + re.escape("".join(CHECKMARK_VARIANTS)) + "]"
