"""
Metadata Extractor
Extracts project metadata from proposal documents
"""

import re
import logging
from typing import Optional
from .base_extractor import BaseExtractor
from app.modules.evaluation.dto import ProjectDto

logger = logging.getLogger(__name__)


class MetadataExtractor(BaseExtractor):
    """Extract project metadata from text"""

    def extract(
        self, text: str, extracted_details: Optional[dict] = None
    ) -> ProjectDto:
        """
        Extract project metadata from proposal text

        Args:
            text: The proposal text
            extracted_details: Optional dictionary with pre-extracted details from DocumentPreprocessor

        Returns:
            ProjectDto object with extracted information
        """
        # Extract values
        title = self._extract_title(text)
        budget = None
        duration_months = 36
        sector = "Unknown"

        # Use pre-extracted details
        if extracted_details:
            budget = extracted_details.get("total_project_cost")
            sector = extracted_details.get("enterprise_type", "Unknown")

        # Format budget as string
        budget_str = "Not specified"
        if budget is not None and budget > 0:
            budget_str = f"₱{budget:,.2f}"

        # Format duration as string
        duration_str = "Not specified"
        if duration_months is not None and duration_months > 0:
            years = duration_months // 12
            months = duration_months % 12
            if years > 0 and months > 0:
                duration_str = f"{years} year{'s' if years > 1 else ''} and {months} month{'s' if months > 1 else ''}"
            elif years > 0:
                duration_str = f"{years} year{'s' if years > 1 else ''}"
            else:
                duration_str = f"{months} month{'s' if months > 1 else ''}"

        return ProjectDto(
            project_title=title,
            budget=budget_str,
            duration=duration_str,
            sector=sector,
        )

    def _extract_title(self, text: str) -> str:
        """
        Extract project title from text

        """
        patterns = [
            r"project\s*title[:\s]+([^\n]+)",
            r"title[:\s]+([^\n]+)",
            r"project\s*name[:\s]+([^\n]+)",
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        logger.warning("Could not extract project title")
        return "Untitled Project"
