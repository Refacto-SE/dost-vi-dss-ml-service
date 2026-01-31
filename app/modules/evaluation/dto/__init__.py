"""
Evaluation Module - DTOs
Data Transfer Objects for project evaluation
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ExtractedProponent(BaseModel):
    """Proponent information extracted from documents"""

    name: str = Field(..., description="Proponent organization or person name")
    email: str = Field(..., description="Contact email address")
    contact_number: str = Field(..., description="Contact phone number")
    address: str = Field(..., description="Physical address")


class ExtractedMetadata(BaseModel):
    """Project metadata extracted from documents"""

    project_title: str = Field(..., description="Title of the project")
    budget: Optional[float] = Field(None, description="Project budget")
    duration_months: Optional[int] = Field(
        None, description="Project duration in months"
    )
    sector: Optional[str] = Field(None, description="Project sector/industry")


class Explanation(BaseModel):
    """Explanation for evaluation scores"""

    summary: str = Field(..., description="Brief summary of the evaluation")
    reasoning: str = Field(..., description="Detailed reasoning")
    factors: List[str] = Field(
        default_factory=list, description="Key factors considered"
    )


class Recommendation(BaseModel):
    """Recommendations for improvement"""

    summary: str = Field(..., description="Summary of recommendations")
    action_items: List[str] = Field(
        default_factory=list, description="Specific action items"
    )


class AiAnalysisSummary(BaseModel):
    """AI-generated analysis summary"""

    strengths_identified: str = Field(
        ..., description="Key strengths identified in the project"
    )
    areas_for_attention: str = Field(
        ..., description="Areas that need attention or improvement"
    )
    market_assessment: str = Field(
        ..., description="Assessment of market potential and viability"
    )


class SectionEvaluation(BaseModel):
    """Evaluation of a specific project section"""

    section_id: str = Field(..., description="Unique section identifier")
    section_name: str = Field(..., description="Name of the section")
    success_score: float = Field(..., ge=0, le=100, description="Success score (0-100)")
    explanation: Explanation
    recommendation: Recommendation


class EvaluationRequest(BaseModel):
    """Request model for project evaluation"""

    project_id: str = Field(..., description="Unique project identifier")
    project_proposal_content: str = Field(
        ..., description="Base64 encoded project proposal (PDF/DOCX)"
    )
    tna_content: str = Field(..., description="Base64 encoded TNA document (PDF/DOCX)")
    project_proposal_filename: str = Field(
        ..., description="Original filename of project proposal"
    )
    tna_filename: str = Field(..., description="Original filename of TNA document")
    project_proposal_filetype: str = Field(..., description="File type: PDF or DOCX")
    tna_filetype: str = Field(..., description="File type: PDF or DOCX")

    class Config:
        json_schema_extra = {
            "example": {
                "project_id": "PROJ-2026-001",
                "project_proposal_content": "JVBERi0xLjQKJeLjz9...",
                "tna_content": "JVBERi0xLjQKJeLjz9...",
                "project_proposal_filename": "proposal.pdf",
                "tna_filename": "tna.pdf",
                "project_proposal_filetype": "PDF",
                "tna_filetype": "PDF",
            }
        }


class EvaluationResponse(BaseModel):
    """Response model for project evaluation"""

    extracted_proponent: ExtractedProponent
    extracted_metadata: ExtractedMetadata
    overall_success_score: float = Field(
        ..., ge=0, le=100, description="Overall success score (0-100)"
    )
    analysis_status: str = Field(
        ...,
        pattern="^(HIGH|MEDIUM|LOW)$",
        description="Analysis status: HIGH, MEDIUM, or LOW",
    )
    section_evaluations: List[SectionEvaluation] = Field(default_factory=list)
    submitted_at: datetime = Field(
        ..., description="Timestamp when the evaluation was submitted"
    )
    ai_analysis_summary: AiAnalysisSummary = Field(
        ..., description="AI-generated analysis summary"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "extracted_proponent": {
                    "name": "Tech Innovations Inc.",
                    "email": "contact@techinnovations.com",
                    "contact_number": "+63-917-123-4567",
                    "address": "123 Innovation St., Tech City",
                },
                "extracted_metadata": {
                    "project_title": "AI-Powered Agricultural System",
                    "budget": 5000000.0,
                    "duration_months": 24,
                    "sector": "Agriculture & Technology",
                },
                "overall_success_score": 78.5,
                "analysis_status": "MEDIUM",
                "section_evaluations": [],
                "submitted_at": "2026-01-31T10:30:00Z",
                "ai_analysis_summary": {
                    "strengths_identified": "Strong technical approach with innovative solutions and experienced team. Clear project objectives aligned with market needs.",
                    "areas_for_attention": "Budget justification needs more detail. Timeline may be optimistic for deliverables. Risk mitigation strategies should be expanded.",
                    "market_assessment": "Good market potential with growing demand in the sector. Competition is moderate. Target market is well-defined but could benefit from more detailed analysis.",
                },
            }
        }


__all__ = [
    "ExtractedProponent",
    "ExtractedMetadata",
    "Explanation",
    "Recommendation",
    "AiAnalysisSummary",
    "SectionEvaluation",
    "EvaluationRequest",
    "EvaluationResponse",
]
