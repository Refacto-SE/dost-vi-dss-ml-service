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
        (rf"{CHECKMARK_REGEX}\s*crop\w*\s*[&and]*\s*animal", "Crop & Animal"),
        (rf"{CHECKMARK_REGEX}\s*forestry\b", "Forestry"),
        (rf"{CHECKMARK_REGEX}\s*fish\w*\s*[&and]*\s*aqua\w*", "Fishing & Aqua"),
        (rf"{CHECKMARK_REGEX}\s*food\s*(?:processing)?", "Food Processing"),
        (rf"{CHECKMARK_REGEX}\s*beverage\w*\b", "Beverage"),
        (rf"{CHECKMARK_REGEX}\s*textile\w*\b", "Textile"),
        (rf"{CHECKMARK_REGEX}\s*wearing\s*apparel\b", "Wearing Apparel"),
        (rf"{CHECKMARK_REGEX}\s*leather\b", "Leather"),
        (rf"{CHECKMARK_REGEX}\s*wood\s*products?\b", "Wood Products"),
        (rf"{CHECKMARK_REGEX}\s*paper\s*products?\b", "Paper Products"),
        (rf"{CHECKMARK_REGEX}\s*chemicals?\b", "Chemicals"),
        (rf"{CHECKMARK_REGEX}\s*pharmaceuticals?\b", "Pharmaceuticals"),
        (rf"{CHECKMARK_REGEX}\s*rubber\s*[&and]*\s*plastics?\b", "Rubber & Plastics"),
        (
            rf"{CHECKMARK_REGEX}\s*non[- ]?metallic\s*minerals?\b",
            "Non-metallic Minerals",
        ),
        (rf"{CHECKMARK_REGEX}\s*fabricated\s*metals?\b", "Fabricated Metals"),
        (rf"{CHECKMARK_REGEX}\s*machin\w*\s*[&and]*\s*equip\w*", "Machinery & Equip."),
        (rf"{CHECKMARK_REGEX}\s*transport\s*equip\w*\b", "Transport Equip"),
        (rf"{CHECKMARK_REGEX}\s*furnitur\w{{0,2}}\b", "Furniture"),
        (rf"{CHECKMARK_REGEX}\s*ict\b", "ICT"),
        (rf"{CHECKMARK_REGEX}\s*other\s*industries\b", "Other Industries"),
        # --- Legacy sectors (kept for backward compatibility) ---
        (rf"{CHECKMARK_REGEX}\s*metals?\s*[&and]*\s*engineer", "Metals & Engineering"),
        (
            rf"{CHECKMARK_REGEX}\s*agricultur\w{{0,2}}(?:[/,\s]*marin\w{{0,2}})?(?:[/,\s]*aquacultur\w{{0,2}})?",
            "Agriculture/Marine/Aquaculture",
        ),
        (
            rf"{CHECKMARK_REGEX}\s*gifts?[,\s]*decors?[,\s]*handicraft",
            "Gifts, Decors, Handicraft",
        ),
        (
            rf"{CHECKMARK_REGEX}\s*others?\b[,:]?\s*(?:please\s+specify[:\s]*)?",
            "Other Industries",
        ),
    ]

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

        logger.warning("Could not extract sector")
        return None
