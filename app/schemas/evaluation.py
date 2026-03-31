"""
Schemas for ML evaluation endpoints
"""

from pydantic import BaseModel, Field
from typing import List, Literal


# Type alias for section names
SectionName = Literal[
    "Technical Readiness",
    "Financial Capacity",
    "Organizational Readiness",
    "Management Capability",
    "Socio-Economic Impact",
    "Environmental and Health Impact & Gender Sensitivity",
]


# ==================== Extracted Data Models ====================


class ProponentDto(BaseModel):
    """Proponent information extracted from project proposal"""

    name: str
    address: str
    email: str
    contact_number: str


class ProjectDto(BaseModel):
    """Project metadata extracted from proposal"""

    project_title: str
    budget: str
    duration: str
    sector: str


# ==================== Evaluation Models ====================


class ActionItemDto(BaseModel):
    """Action item for recommendations"""

    description: str
    display_order: int = Field(..., ge=1, description="Display order (1-based)")


class RecommendationDto(BaseModel):
    """Recommendations for improvement"""

    category: Literal["Financial", "Technical", "Team", "Market", "Operations"]
    impact_level: Literal["High Impact", "Medium Impact", "Low Impact"]
    title: str
    description: str
    display_order: int = Field(..., ge=1, description="Display order (1-based)")
    action_items: List[ActionItemDto]


class ModelMetadataDto(BaseModel):
    """Model version metadata"""

    model_name: str
    version_tag: str
    storage_path: str


class EvaluationExplanationDto(BaseModel):
    """Explanation for a section evaluation"""

    reasoning: str
    key_insights: str


class AnalysisSummaryDto(BaseModel):
    """AI-generated analysis summary"""

    strengths: str
    areas_for_attention: str
    market_assessment: str


class SectionEvaluationDto(BaseModel):
    """Evaluation of a specific section"""

    section_name: SectionName
    section_id: str
    success_label: str = Field(
        ...,
        description="Classification label derived from the ML score: 'High', 'Medium', or 'Low'",
    )
    confidence_score: float = Field(
        ..., ge=0, le=100, description="Confidence score between 0 and 100"
    )
    explanation: EvaluationExplanationDto
    recommendations: List[RecommendationDto]
    model_version: ModelMetadataDto


class MetaEvaluationDto(BaseModel):
    """Meta evaluation with overall scores"""

    overall_success_rate: float = Field(
        ..., ge=0, le=100, description="Overall success rate (0-100)"
    )
    overall_confidence: float = Field(
        ..., ge=0, le=100, description="Overall confidence (0-100)"
    )
    status_label: str
    recommendationSummary: str


# ==================== Request/Response Models ====================


class MLRequest(BaseModel):
    """Request model for ML evaluation"""

    proposal_content: str = Field(..., description="Base64 encoded PDF/DOCX")
    tna_content: str = Field(..., description="Base64 encoded PDF/DOCX")


class MLResponse(BaseModel):
    """Response model for ML evaluation"""

    proponent: ProponentDto
    project: ProjectDto
    sections: List[SectionEvaluationDto]
    meta_evaluation: MetaEvaluationDto
    analysis_summary: AnalysisSummaryDto
