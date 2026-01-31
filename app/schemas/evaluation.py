"""
Schemas for ML evaluation endpoints
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ==================== Extracted Data Models ====================


class ExtractedProponent(BaseModel):
    """Proponent information extracted from project proposal"""

    name: str
    email: str
    contact_number: str
    address: str


class ExtractedMetadata(BaseModel):
    """Project metadata extracted from proposal"""

    project_title: str
    budget: Optional[float] = None
    duration_months: Optional[int] = None
    sector: Optional[str] = None


# ==================== Evaluation Models ====================


class Explanation(BaseModel):
    """Explanation for a section evaluation"""

    summary: str
    reasoning: str
    factors: List[str]


class Recommendation(BaseModel):
    """Recommendations for improvement"""

    summary: str
    action_items: List[str]


class AIAnalysisSummary(BaseModel):
    """AI-generated analysis summary"""

    strengths_identified: str
    areas_for_attention: str
    market_assessment: str


class SectionEvaluation(BaseModel):
    """Evaluation of a specific section"""

    section_id: str
    section_name: str
    success_score: float = Field(
        ..., ge=0, le=100, description="Score between 0 and 100"
    )
    explanation: Explanation
    recommendation: Recommendation


# ==================== Request/Response Models ====================


class MLRequest(BaseModel):
    """Request model for ML evaluation"""

    project_id: str
    project_proposal_content: str = Field(..., description="Base64 encoded PDF/DOCX")
    tna_content: str = Field(..., description="Base64 encoded PDF/DOCX")
    project_proposal_filename: str
    tna_filename: str
    project_proposal_filetype: str = Field(..., pattern="^(PDF|DOCX|pdf|docx)$")
    tna_filetype: str = Field(..., pattern="^(PDF|DOCX|pdf|docx)$")


class MLResponse(BaseModel):
    """Response model for ML evaluation"""

    extracted_proponent: ExtractedProponent
    extracted_metadata: ExtractedMetadata
    overall_success_score: float = Field(
        ..., ge=0, le=100, description="Overall score between 0 and 100"
    )
    analysis_status: str = Field(
        ...,
        pattern="^(HIGH|MEDIUM|LOW)$",
        description="Analysis status: HIGH, MEDIUM, or LOW",
    )
    section_evaluations: List[SectionEvaluation]
    submitted_at: datetime
    ai_analysis_summary: AIAnalysisSummary
