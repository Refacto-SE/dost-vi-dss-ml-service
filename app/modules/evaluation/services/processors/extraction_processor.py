"""
Extraction Processor
Simplified processor that delegates all extraction to DocumentPreprocessor
"""

import tempfile
import os
import logging
from typing import Dict, Any, Optional
from app.modules.evaluation.dto import ProponentDto, ProjectDto
from app.ml.data.preprocess.document_preprocessor import DocumentPreprocessor

logger = logging.getLogger(__name__)


class ExtractionProcessor:
    """
    Processor for extracting information from documents

    This class now serves as a thin wrapper around DocumentPreprocessor,
    which handles all the actual extraction logic.
    """

    async def extract_all_details(
        self, proposal_bytes: bytes, filename: str = "No filename provided"
    ) -> Optional[Dict[str, Any]]:
        """
        Extract all project details using DocumentPreprocessor

        This is the main extraction method that handles everything:
        - Financial details
        - Organizational details
        - Project aspects
        - Proponent information
        - Project metadata

        Args:
            proposal_bytes: PDF file bytes
            filename: Original filename

        Returns:
            Dictionary with all extracted project details, or None on failure
        """
        temp_file = None
        try:
            # Create temporary file for DocumentPreprocessor
            with tempfile.NamedTemporaryFile(
                delete=False, suffix=".pdf", mode="wb"
            ) as temp_file:
                temp_file.write(proposal_bytes)
                temp_path = temp_file.name

            # Extract using DocumentPreprocessor
            with DocumentPreprocessor(temp_path, filename) as preprocessor:
                details = preprocessor.extract_project_details()

                if details and details.is_valid:
                    logger.info(
                        f"Successfully extracted all project details from {filename}"
                    )
                    return details.to_dict()
                else:
                    logger.warning(f"Could not extract valid details from {filename}")
                    return None

        except Exception as e:
            logger.error(
                f"Failed to extract project details from {filename}: {e}", exc_info=True
            )
            return None
        finally:
            # Clean up temporary file
            if temp_file:
                temp_path = temp_file.name
                if os.path.exists(temp_path):
                    try:
                        os.unlink(temp_path)
                    except Exception as e:
                        logger.warning(f"Failed to delete temp file {temp_path}: {e}")

    def extract_proponent(self, extracted_details: Dict[str, Any]) -> ProponentDto:
        """
        Extract proponent information from already-extracted details

        Args:
            extracted_details: Dictionary with all extracted details

        Returns:
            ProponentDto with proponent information
        """
        logger.info("Creating ProponentDto from extracted details")
        return ProponentDto(
            name=extracted_details.get("proponent_name") or "Unknown Organization",
            address=extracted_details.get("proponent_address") or "Address not found",
            email=extracted_details.get("proponent_email") or "no-email@example.com",
            contact_number=extracted_details.get("proponent_contact_number") or "N/A",
        )

    def extract_metadata(self, extracted_details: Dict[str, Any]) -> ProjectDto:
        """
        Extract project metadata from already-extracted details

        Args:
            extracted_details: Dictionary with all extracted details

        Returns:
            ProjectDto with project metadata
        """
        logger.info("Creating ProjectDto from extracted details")

        # Format budget
        budget = extracted_details.get("total_project_cost")
        budget_str = "Not specified"
        if budget is not None and budget > 0:
            budget_str = f"₱{budget:,.2f}"

        # Duration - default to 36 months (3 years) as per original logic
        duration_str = "3 years"

        # Sector from enterprise type
        sector = extracted_details.get("enterprise_type") or "Unknown"

        # Project title
        title = extracted_details.get("project_title") or "Untitled Project"

        return ProjectDto(
            project_title=title,
            budget=budget_str,
            duration=duration_str,
            sector=sector,
        )
