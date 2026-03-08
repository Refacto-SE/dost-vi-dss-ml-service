"""
Extraction Processor
Simplified processor that delegates all extraction to DocumentExtractor
and enriches results with BERT embeddings and organizational feature vectors.
"""

import tempfile
import os
import logging
from typing import Dict, Any, Optional
from app.modules.evaluation.dto import ProponentDto, ProjectDto
from app.ml.data.extraction.document_extractor import DocumentExtractor
from app.modules.evaluation.services.processors.bert_feature_extractor import (
    BERTFeatureExtractor,
)
from app.modules.evaluation.services.processors.organizational_feature_extractor import (
    OrganizationalFeatureExtractor,
)

logger = logging.getLogger(__name__)


class ExtractionProcessor:
    """
    Processor for extracting information from documents

    This class now serves as a thin wrapper around DocumentExtractor,
    which handles all the actual extraction logic, then enriches the
    result with BERT embeddings and organizational feature vectors.
    """

    def __init__(self):
        self._bert_extractor = BERTFeatureExtractor()
        self._org_extractor = OrganizationalFeatureExtractor()

    async def extract_all_details(
        self, proposal_bytes: bytes, filename: str = "No filename provided"
    ) -> Optional[Dict[str, Any]]:
        """
        Extract all project details using DocumentExtractor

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
            # Create temporary file for DocumentExtractor
            with tempfile.NamedTemporaryFile(
                delete=False, suffix=".pdf", mode="wb"
            ) as temp_file:
                temp_file.write(proposal_bytes)
                temp_path = temp_file.name

            # Extract using DocumentExtractor
            with DocumentExtractor(temp_path, filename) as extractor:
                details = extractor.extract_project_details()

                if details:
                    logger.info(
                        f"Successfully extracted all project details from {filename}"
                    )
                    extracted = details.to_dict()

                    # Enrich with BERT embeddings for aspect evaluators
                    try:
                        extracted = self._bert_extractor.enrich(extracted)
                    except Exception as e:
                        logger.warning(
                            "BERT enrichment failed, evaluators will use zero vectors: %s",
                            e,
                        )

                    # Enrich with organizational feature vector
                    try:
                        extracted = self._org_extractor.enrich(extracted)
                    except Exception as e:
                        logger.warning(
                            "Organizational feature enrichment failed: %s", e
                        )

                    return extracted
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

    async def extract_aspects_only(
        self, proposal_bytes: bytes, filename: str = "No filename provided"
    ) -> Optional[Dict[str, Any]]:
        """
        Extract only the five aspect sections from a document.

        Skips all financial, organizational, proponent, and metadata extraction
        as well as BERT embedding enrichment — significantly faster when only
        aspect text is needed.

        Args:
            proposal_bytes: PDF file bytes
            filename: Original filename

        Returns:
            Dictionary with keys: marketing_aspect, technological_aspect,
            financial_aspect, socio_economic_aspect, management_aspect.
            Returns None on failure.
        """
        temp_file = None
        try:
            with tempfile.NamedTemporaryFile(
                delete=False, suffix=".pdf", mode="wb"
            ) as temp_file:
                temp_file.write(proposal_bytes)
                temp_path = temp_file.name

            with DocumentExtractor(temp_path, filename) as extractor:
                (
                    marketing,
                    technological,
                    financial,
                    socio_economic,
                    management,
                ) = extractor.extract_aspects()

            from app.ml.data.extraction.schemas.project import ProjectDetails

            details = ProjectDetails(
                # Only aspects are populated; everything else is None
                marketing_aspect=marketing,
                technological_aspect=technological,
                financial_aspect=financial,
                socio_economic_aspect=socio_economic,
                management_aspect=management,
                profit_status=None,
                organization_type=None,
                enterprise_type=None,
                sector=None,
                years_operated=None,
                total_workers=None,
                ifund=None,
                total_project_cost=None,
                proponent_equity=None,
                filename=filename,
            )

            logger.info(f"Aspect-only extraction completed for '{filename}'")
            return details.to_dict()

        except Exception as e:
            logger.error(
                f"Aspect-only extraction failed for '{filename}': {e}", exc_info=True
            )
            return None
        finally:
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
        budget_str = "0"
        if budget is not None and budget > 0:
            budget_str = f"{budget}"

        # Duration - default to 36 months
        duration_str = "36"

        # Sector from enterprise type
        sector = extracted_details.get("sector") or "Unknown"

        # Project title
        title = extracted_details.get("project_title") or "Untitled Project"

        return ProjectDto(
            project_title=title,
            budget=budget_str,
            duration=duration_str,
            sector=sector,
        )
