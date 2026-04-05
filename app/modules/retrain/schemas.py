"""
Retrain endpoint request/response schemas.

Payload contract
----------------
Each record provides:
  - features: explicitly typed organizational fields + raw aspect text strings
  - labels: one classification label (high|medium|low) per aspect

The endpoint converts raw aspect texts to BERT embeddings internally.
"""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field

AspectLabel = Literal["high", "medium", "low"]


class OrganizationalFeatures(BaseModel):
    """Organisational features (categorical fields are raw string labels)."""

    profit_status: str
    organization_type: str
    enterprise_type: str
    years_operated: int
    total_workers: int
    ifund: float
    total_project_cost: float
    proponent_equity: float


class AspectTexts(BaseModel):
    """Raw text content per aspect — will be embedded by the BERT pipeline."""

    marketing_aspect: str = Field(..., min_length=1)
    technological_aspect: str = Field(..., min_length=1)
    financial_aspect: str = Field(..., min_length=1)
    management_aspect: str = Field(..., min_length=1)
    socio_economic_aspect: str = Field(..., min_length=1)
    environmental_aspect: str = Field(..., min_length=1)


class FeatureRecord(BaseModel):
    """Combined feature payload — org features + raw aspect texts."""

    # Organisational features (categorical fields are raw string labels)
    profit_status: str
    organization_type: str
    enterprise_type: str
    years_operated: int
    total_workers: int
    ifund: float
    total_project_cost: float
    proponent_equity: float

    # Raw aspect texts (not embeddings)
    marketing_aspect: str = Field(..., min_length=1)
    technological_aspect: str = Field(..., min_length=1)
    financial_aspect: str = Field(..., min_length=1)
    management_aspect: str = Field(..., min_length=1)
    socio_economic_aspect: str = Field(..., min_length=1)
    environmental_aspect: str = Field(..., min_length=1)


class LabelRecord(BaseModel):
    """Per-aspect classification labels for a single training record."""

    technological_aspect: AspectLabel
    financial_aspect: AspectLabel
    marketing_aspect: AspectLabel
    management_aspect: AspectLabel
    socio_economic_aspect: AspectLabel
    environmental_aspect: AspectLabel


class TrainRecord(BaseModel):
    """A single labeled training record."""

    features: FeatureRecord
    labels: LabelRecord


class RetrainRequest(BaseModel):
    """Payload for POST /retrain."""

    records: List[TrainRecord] = Field(..., min_length=1)


class RetrainResponse(BaseModel):
    """Response from POST /retrain."""

    success: bool
    rows_appended: int
    message: str
    stdout: Optional[str] = None
    stderr: Optional[str] = None
