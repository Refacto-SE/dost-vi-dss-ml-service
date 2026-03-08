"""
Sector Extractor
Extracts business activity/sector from proposal documents
"""

import re
import logging
from ..base_extractor import BaseExtractor
from ..utils import CHECKMARK_REGEX

logger = logging.getLogger(__name__)


class SectorExtractor(BaseExtractor[str | None]):
    """Extract business activity sector from checkmark-based choices.

    Handles the "Business Activity/ies" section of the proposal form:
        - Crop & Animal
        - Forestry
        - Fishing & Aqua
        - Food Processing
        - Beverage
        - Textile
        - Wearing Apparel
        - Leather
        - Wood Products
        - Paper Products
        - Chemicals
        - Pharmaceuticals
        - Rubber & Plastics
        - Non-metallic Minerals
        - Fabricated Metals
        - Machinery & Equip.
        - Transport Equip
        - Furniture
        - ICT
        - Other Industries
        # Legacy sectors (kept for backward compatibility)
        - Metals & Engineering
        - Agriculture/Marine/Aquaculture
        - Gifts, decors, handicraft
        - Others (with user-specified value)
    """

    # Pattern: checkmark followed by sector name (allowing for OCR errors)
    SECTOR_PATTERNS: list[tuple[str, str]] = [
        # --- New sectors ---
        (rf"{CHECKMARK_REGEX}\s*crop\w*\s*[&and]*\s*animal", "crop & animal"),
        (rf"{CHECKMARK_REGEX}\s*forestry\b", "forestry"),
        (rf"{CHECKMARK_REGEX}\s*fish\w*\s*[&and]*\s*aqua\w*", "fishing & aqua"),
        (rf"{CHECKMARK_REGEX}\s*food\s*(?:processing)?", "food processing"),
        (rf"{CHECKMARK_REGEX}\s*beverage\w*\b", "beverage"),
        (rf"{CHECKMARK_REGEX}\s*textile\w*\b", "textile"),
        (rf"{CHECKMARK_REGEX}\s*wearing\s*apparel\b", "wearing apparel"),
        (rf"{CHECKMARK_REGEX}\s*leather\b", "leather"),
        (rf"{CHECKMARK_REGEX}\s*wood\s*products?\b", "wood products"),
        (rf"{CHECKMARK_REGEX}\s*paper\s*products?\b", "paper products"),
        (rf"{CHECKMARK_REGEX}\s*chemicals?\b", "chemicals"),
        (rf"{CHECKMARK_REGEX}\s*pharmaceuticals?\b", "pharmaceuticals"),
        (rf"{CHECKMARK_REGEX}\s*rubber\s*[&and]*\s*plastics?\b", "rubber & plastics"),
        (
            rf"{CHECKMARK_REGEX}\s*non[- ]?metallic\s*minerals?\b",
            "non-metallic minerals",
        ),
        (rf"{CHECKMARK_REGEX}\s*fabricated\s*metals?\b", "fabricated metals"),
        (rf"{CHECKMARK_REGEX}\s*machin\w*\s*[&and]*\s*equip\w*", "machinery & equip."),
        (rf"{CHECKMARK_REGEX}\s*transport\s*equip\w*\b", "transport equip"),
        (rf"{CHECKMARK_REGEX}\s*furnitur\w{{0,2}}\b", "furniture"),
        (rf"{CHECKMARK_REGEX}\s*ict\b", "ict"),
        (rf"{CHECKMARK_REGEX}\s*other\s*industries\b", "other industries"),
        # --- Legacy sectors (kept for backward compatibility) ---
        (rf"{CHECKMARK_REGEX}\s*metals?\s*[&and]*\s*engineer", "metals & engineering"),
        (
            rf"{CHECKMARK_REGEX}\s*agricultur\w{{0,2}}(?:[/,\s]*marin\w{{0,2}})?(?:[/,\s]*aquacultur\w{{0,2}})?",
            "agriculture/marine/aquaculture",
        ),
        (
            rf"{CHECKMARK_REGEX}\s*gifts?[,\s]*decors?[,\s]*handicraft",
            "gifts, decors, handicraft",
        ),
    ]

    OTHERS_PATTERN = (
        rf"{CHECKMARK_REGEX}\s*others?\b[,:]?\s*(?:please\s+specify[:\s]*)?\s*(.+)"
    )

    def extract(self, text: str) -> str | None:
        """Extract business activity sector from proposal text.

        Args:
            text: The proposal text (should be lowercased)

        Returns:
            Sector name if found, None otherwise
        """
        if not text:
            return None

        for pattern, sector in self.SECTOR_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                logger.info(f"Extracted sector: {sector}")
                return sector

        # Handle "Others, please specify:" with a user-provided value
        others_match = re.search(self.OTHERS_PATTERN, text, re.IGNORECASE)
        if others_match:
            specified = others_match.group(1).strip().rstrip(".")
            if specified:
                logger.info(f"Extracted sector (others): {specified}")
                return specified
            logger.info("Extracted sector: others (no specification)")
            return "others"

        logger.warning("Could not extract sector")
        return None
