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

            # Step 2: Extract text from documents
            proposal_text = self.extraction_processor.extract_text(proposal_bytes)

            # Note: To be implemented later
            # tna_text = self.extraction_processor.extract_text(tna_bytes)

            # Step 3: Extract detailed project information
            extracted_details = (
                await self.extraction_processor.extract_detailed_project_info(
                    proposal_bytes
                )
            )

            # Step 4: Extract proponent information
            proponent = self.extraction_processor.extract_proponent(proposal_text)

            # Step 5: Extract project metadata
            metadata = self.extraction_processor.extract_metadata(
                proposal_text, extracted_details
            )

            # Step 6: Evaluate sections
            sections = self.section_processor.evaluate_sections(extracted_details)

            # Step 7: Calculate overall score
            overall_score = self.meta_processor.calculate_overall_score(sections)

            # Step 8: Generate AI analysis summary
            ai_summary = self.meta_processor.generate_ai_summary(
                sections, overall_score
            )

            # Step 9: Calculate overall confidence
            overall_confidence = self.meta_processor.calculate_overall_confidence(
                sections
            )

            # Step 10: Determine status label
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
