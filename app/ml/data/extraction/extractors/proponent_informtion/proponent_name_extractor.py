"""
Proponent Name Extractor
Extracts proponent/organization name from proposal documents
"""

import re
import logging
from typing import Optional
<<<<<<< HEAD
from titlecase import titlecase
=======
<<<<<<<< HEAD:app/ml/data/extraction/extractors/proponent_name_extractor.py
from titlecase import titlecase
========
>>>>>>>> c7f2507 (feat: ml models and local llm (#19)):app/ml/data/extraction/extractors/proponent_informtion/proponent_name_extractor.py
>>>>>>> c7f2507 (feat: ml models and local llm (#19))
from ..base_extractor import BaseExtractor

logger = logging.getLogger(__name__)


class ProponentNameExtractor(BaseExtractor[Optional[str]]):
    """Extract proponent name from text"""

    def extract(self, text: str) -> Optional[str]:
        """
        Extract proponent name from proposal text

        Args:
            text: The proposal text (lowercase)

        Returns:
            Proponent name if found, None otherwise
        """
        patterns = [
            r"name\s+of\s+firm[:\s]+([^\n]+)",
            r"name\s+of\s+enterprise[:\s]+([^\n]+)",
            r"company\s*name[:\s]+([^\n]+)",
            r"organization[:\s]+([^\n]+)",
            r"proponent[:\s]+([^\n]+)",
            r"firm\s*name[:\s]+([^\n]+)",
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                # Basic validation - should be reasonable length
                if 2 < len(name) < 200:
                    name = titlecase(name)
                    logger.info(f"Extracted proponent name: {name}")
                    return name

        logger.warning("Could not extract proponent name")
        return None
