"""
Project Title Extractor
Extracts project title from proposal documents
"""

import re
import logging
from typing import Optional
from .base_extractor import BaseExtractor

logger = logging.getLogger(__name__)


class ProjectTitleExtractor(BaseExtractor[Optional[str]]):
    """Extract project title from text"""

    def extract(self, text: str) -> Optional[str]:
        """
        Extract project title from proposal text

        Args:
            text: The proposal text (lowercase)

        Returns:
            Project title if found, None otherwise
        """
        patterns = [
            r"project\s*title[:\s]+([^\n]+)",
            r"title[:\s]+([^\n]+)",
            r"project\s*name[:\s]+([^\n]+)",
            r"proposal\s*title[:\s]+([^\n]+)",
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                title = match.group(1).strip()
                # Basic validation - should be reasonable length
                if 3 < len(title) < 500:
                    logger.info(f"Extracted project title: {title}")
                    return title

        logger.warning("Could not extract project title")
        return None
