"""
Project Title Extractor
Extracts project title from proposal documents
"""

import re
import logging
from typing import Optional
from titlecase import titlecase
from ..base_extractor import BaseExtractor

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
        # Known section headers that signal the end of the title
        stop_headers = (
            r"proponent|address|contact|email|phone|date|"
            r"business\s*activity|enterprise|organization|"
            r"total\s*project|funding|budget"
        )

        # Capture everything after the label until a known section header
        patterns = [
            rf"project\s*title\s*[:\s]+(.+?)(?=\n\s*(?:{stop_headers}))",
            rf"title\s*[:\s]+(.+?)(?=\n\s*(?:{stop_headers}))",
            rf"project\s*name\s*[:\s]+(.+?)(?=\n\s*(?:{stop_headers}))",
            rf"proposal\s*title\s*[:\s]+(.+?)(?=\n\s*(?:{stop_headers}))",
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                # Collapse newlines and extra whitespace into single spaces
                title = re.sub(r"\s+", " ", match.group(1)).strip()
                # Basic validation - should be reasonable length
                if 3 < len(title) < 500:
                    title = titlecase(title)
                    logger.info(f"Extracted project title: {title}")
                    return title

        logger.warning("Could not extract project title")
        return None
