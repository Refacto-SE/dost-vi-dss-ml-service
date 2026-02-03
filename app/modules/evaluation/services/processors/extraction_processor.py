"""
Extraction Processor
Handles extraction of text and project details from documents
"""

import tempfile
import os
import logging
from typing import Dict, Any
from app.modules.evaluation.extractors import (
    TextExtractor,
    ProponentExtractor,
    MetadataExtractor,
)
from app.modules.evaluation.dto import ProponentDto, ProjectDto
from app.ml.data.preprocess.document_preprocessor import DocumentPreprocessor

logger = logging.getLogger(__name__)


class ExtractionProcessor:
    """Processor for extracting information from documents"""

    def __init__(self):
        self.text_extractor = TextExtractor()
        self.proponent_extractor = ProponentExtractor()
        self.metadata_extractor = MetadataExtractor()

    def extract_text(self, proposal_bytes: bytes) -> str:
        """
        Extract raw text from proposal document

        Args:
            proposal_bytes: PDF file bytes

        Returns:
            Extracted text content
        """
        logger.info("Extracting text from proposal document")
        return self.text_extractor.extract(proposal_bytes)

    async def extract_detailed_project_info(
        self, proposal_bytes: bytes, filename: str = "No filename provided"
    ) -> Dict[str, Any]:
        """
        Extract detailed project information using DocumentPreprocessor

        Args:
            proposal_bytes: PDF file bytes
            filename: Original filename

        Returns:
            Dictionary with extracted project details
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
                        f"Successfully extracted project details from {filename}"
                    )
                    return details.to_dict()
                else:
                    logger.warning(
                        f"Could not extract valid details from {filename}, using defaults"
                    )
                    return {}

        except Exception as e:
            logger.error(
                f"Failed to extract project details from {filename}: {e}", exc_info=True
            )
            return {}
        finally:
            # Clean up temporary file
            if temp_file:
                temp_path = temp_file.name
                if os.path.exists(temp_path):
                    try:
                        os.unlink(temp_path)
                    except Exception as e:
                        logger.warning(f"Failed to delete temp file {temp_path}: {e}")

    def extract_proponent(self, proposal_text: str) -> ProponentDto:
        """
        Extract proponent information from proposal text

        Args:
            proposal_text: Extracted proposal text

        Returns:
            ProponentDto with proponent information
        """
        logger.info("Extracting proponent information")
        return self.proponent_extractor.extract(proposal_text)

    def extract_metadata(
        self, proposal_text: str, extracted_details: Dict[str, Any]
    ) -> ProjectDto:
        """
        Extract project metadata

        Args:
            proposal_text: Extracted proposal text
            extracted_details: Dictionary with detailed project info

        Returns:
            ProjectDto with project metadata
        """
        logger.info("Extracting project metadata")
        return self.metadata_extractor.extract(proposal_text, extracted_details)
