"""
Evaluation Service
Business logic for project evaluation
Orchestrates processors to evaluate project proposals
"""

import logging
from app.modules.evaluation.services.processors import (
    FileProcessor,
    ExtractionProcessor,
    SectionProcessor,
    MetaProcessor,
)
from app.common.exceptions.http_exceptions import (
    BadRequestException,
    InternalServerException,
)

logger = logging.getLogger(__name__)


class EvaluationService:
    """
    Evaluation service - handles project evaluation logic
    Orchestrates processors to evaluate project proposals
    """

    def __init__(self):
        """Initialize the evaluation service with all processors"""
        self.file_processor = FileProcessor()
        self.extraction_processor = ExtractionProcessor()
        self.section_processor = SectionProcessor()
        self.meta_processor = MetaProcessor()

    async def evaluate_project(
        self,
        proposal_content: str,
        tna_content: str,
    ) -> dict:
        """
        Evaluate a project based on proposal and TNA documents

        Args:
            proposal_content: Base64 encoded proposal document
            tna_content: Base64 encoded TNA document

        Returns:
            dict: Evaluation results

        Raises:
            BadRequestException: If input validation fails
            InternalServerException: If evaluation processing fails
        """
        try:
            logger.info("Starting project evaluation")

            # Step 1: Decode base64 files
            proposal_bytes, tna_bytes = self.file_processor.decode_files(
                proposal_content, tna_content
            )

            # Step 2: Extract ALL details using DocumentExtractor
            # This handles: financial, organizational, aspects, proponent, and metadata
            extracted_details = await self.extraction_processor.extract_all_details(
                proposal_bytes
            )

            if not extracted_details:
                raise BadRequestException(
                    "Failed to extract project details from proposal document"
                )

            # Step 3: Extract proponent information from extracted details
            proponent = self.extraction_processor.extract_proponent(extracted_details)

            # Step 4: Extract project metadata from extracted details
            metadata = self.extraction_processor.extract_metadata(extracted_details)

            # Step 5: Evaluate sections
            sections = self.section_processor.evaluate_sections(extracted_details)

            # Step 6: Calculate overall score
            overall_score = self.meta_processor.calculate_overall_score(sections)

            # Step 7: Generate AI analysis summary
            ai_summary = self.meta_processor.generate_ai_summary(
                sections, overall_score
            )

            # Step 8: Calculate overall confidence
            overall_confidence = self.meta_processor.calculate_overall_confidence(
                sections
            )

            # Step 9: Determine status label
            status_label = self.meta_processor.determine_status_label(overall_score)

            # Step 11: Generate recommendation summary
            recommendation_summary = (
                self.meta_processor.generate_recommendation_summary(
                    overall_score, sections
                )
            )

            # Step 12: Create meta evaluation
            meta_evaluation = self.meta_processor.create_meta_evaluation(
                overall_score,
                overall_confidence,
                status_label,
                recommendation_summary,
            )

            logger.info("Project evaluation completed successfully")
            print(f"Evaluation results - Proponent: {proponent}, Project: {metadata}")

            return {
                "proponent": proponent,
                "project": metadata,
                "sections": sections,
                "meta_evaluation": meta_evaluation,
                "analysis_summary": ai_summary,
            }

        except BadRequestException:
            raise
        except Exception as e:
            logger.error(f"Evaluation failed: {e}", exc_info=True)
            raise InternalServerException(f"Evaluation failed: {str(e)}")


evaluation_service = EvaluationService()
