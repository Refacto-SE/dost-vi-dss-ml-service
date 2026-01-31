"""
Evaluation Service
Business logic for project evaluation
"""

import base64
from typing import List, Tuple
from datetime import datetime
from app.modules.evaluation.dto import (
    ExtractedProponent,
    ExtractedMetadata,
    SectionEvaluation,
    Explanation,
    Recommendation,
    AiAnalysisSummary,
)
from app.common.exceptions.http_exceptions import (
    BadRequestException,
    InternalServerException,
)


class EvaluationService:
    """
    Evaluation service - handles project evaluation logic
    """

    def __init__(self):
        """Initialize the evaluation service"""
        pass

    async def evaluate_project(
        self,
        project_id: str,
        proposal_content: str,
        tna_content: str,
        proposal_filename: str,
        tna_filename: str,
        proposal_filetype: str,
        tna_filetype: str,
    ) -> dict:
        """
        Evaluate a project based on proposal and TNA documents

        Args:
            project_id: Unique project identifier
            proposal_content: Base64 encoded proposal document
            tna_content: Base64 encoded TNA document
            proposal_filename: Original proposal filename
            tna_filename: Original TNA filename
            proposal_filetype: Proposal file type (PDF/DOCX)
            tna_filetype: TNA file type (PDF/DOCX)

        Returns:
            dict: Evaluation results

        Raises:
            BadRequestException: If input validation fails
            InternalServerException: If evaluation processing fails
        """
        try:
            # Step 1: Decode base64 files
            proposal_bytes, tna_bytes = self._decode_files(
                proposal_content, tna_content
            )

            # Step 2: Extract text from documents
            proposal_text = await self._extract_text(proposal_bytes, proposal_filetype)
            tna_text = await self._extract_text(tna_bytes, tna_filetype)

            # Step 3: Extract proponent information
            proponent = await self._extract_proponent_info(proposal_text)

            # Step 4: Extract project metadata
            metadata = await self._extract_metadata(proposal_text)

            # Step 5: Evaluate sections
            sections = await self._evaluate_sections(proposal_text, tna_text)

            # Step 6: Calculate overall score
            overall_score = self._calculate_overall_score(sections)

            # Step 7: Generate analysis status
            analysis_status = self._generate_analysis_status(overall_score)

            # Step 8: Generate AI analysis summary
            ai_summary = self._generate_ai_analysis_summary(sections, overall_score)

            return {
                "extracted_proponent": proponent,
                "extracted_metadata": metadata,
                "overall_success_score": overall_score,
                "analysis_status": analysis_status,
                "section_evaluations": sections,
                "submitted_at": datetime.utcnow(),
                "ai_analysis_summary": ai_summary,
            }

        except BadRequestException:
            raise
        except Exception as e:
            raise InternalServerException(f"Evaluation failed: {str(e)}")

    def _decode_files(
        self, proposal_content: str, tna_content: str
    ) -> Tuple[bytes, bytes]:
        """Decode base64 encoded files"""
        try:
            proposal_bytes = base64.b64decode(proposal_content)
            tna_bytes = base64.b64decode(tna_content)
            return proposal_bytes, tna_bytes
        except Exception as e:
            raise BadRequestException(f"Failed to decode files: {str(e)}")

    async def _extract_text(self, file_bytes: bytes, file_type: str) -> str:
        """
        Extract text from PDF or DOCX

        TODO: Implement using PyPDF2, pdfplumber, or python-docx
        """
        # Placeholder implementation
        return f"Extracted text from {file_type} document"

    async def _extract_proponent_info(self, text: str) -> ExtractedProponent:
        """
        Extract proponent information using NLP/LLM

        TODO: Implement using LLM (GPT, Claude) or NER models
        """
        return ExtractedProponent(
            name="Example Company",
            email="contact@example.com",
            contact_number="+63-123-456-7890",
            address="123 Street, City",
        )

    async def _extract_metadata(self, text: str) -> ExtractedMetadata:
        """
        Extract project metadata

        TODO: Implement using or regex patterns
        """
        return ExtractedMetadata(
            project_title="Sample Project",
            budget=500000.0,
            duration_months=12,
            sector="Technology",
        )

    async def _evaluate_sections(
        self, proposal_text: str, tna_text: str
    ) -> List[SectionEvaluation]:
        """
        Evaluate each section of the proposal

        TODO: Implement ML evaluation logic
        """
        return [
            SectionEvaluation(
                section_id="section-1",
                section_name="Executive Summary",
                success_score=85.5,
                explanation=Explanation(
                    summary="Strong executive summary",
                    reasoning="Clear objectives and well-defined scope",
                    factors=["Clear objectives", "Well-structured"],
                ),
                recommendation=Recommendation(
                    summary="Minor improvements needed",
                    action_items=["Add market analysis", "Include risk assessment"],
                ),
            )
        ]

    def _calculate_overall_score(self, sections: List[SectionEvaluation]) -> float:
        """Calculate overall success score from section scores"""
        if not sections:
            return 0.0
        return sum(s.success_score for s in sections) / len(sections)

    def _generate_analysis_status(self, score: float) -> str:
        """Generate analysis status based on score"""
        if score >= 80:
            return "HIGH"
        elif score >= 60:
            return "MEDIUM"
        else:
            return "LOW"

    def _generate_ai_analysis_summary(
        self, sections: List[SectionEvaluation], overall_score: float
    ) -> AiAnalysisSummary:
        """
        Generate AI analysis summary

        TODO: Implement LLM-based analysis
        """
        # Placeholder implementation
        strengths = (
            "Strong technical approach with clear objectives and well-defined scope."
        )
        areas_for_attention = "Budget justification needs more detail. Risk mitigation strategies should be expanded."
        market_assessment = "Good market potential with growing demand. Competition analysis could be more comprehensive."

        return AiAnalysisSummary(
            strengths_identified=strengths,
            areas_for_attention=areas_for_attention,
            market_assessment=market_assessment,
        )


# Singleton instance
evaluation_service = EvaluationService()
