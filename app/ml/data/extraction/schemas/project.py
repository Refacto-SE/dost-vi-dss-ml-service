from dataclasses import dataclass


@dataclass
class ProjectDetails:
    """Schema for extracted project details"""

    # Financial details
    profit_status: str | None
    organization_type: str | None
    enterprise_type: str | None
    sector: str | None
    years_operated: int | None
    total_workers: int | None
    ifund: float | None
    total_project_cost: float | None
    proponent_equity: float | None

    # Aspects
    marketing_aspect: str | None
    technological_aspect: str | None
    financial_aspect: str | None
    socio_economic_aspect: str | None
    environmental_aspect: str | None
    management_aspect: str | None

    # Proponent information
    proponent_name: str | None = None
    proponent_address: str | None = None
    proponent_email: str | None = None
    proponent_contact_number: str | None = None

    # Project metadata
    project_title: str | None = None

    # System fields
    filename: str | None = None

    @property
    def is_valid(self) -> bool:
        required_fields = [
            self.total_project_cost,
            self.ifund,
            self.proponent_equity,
            self.marketing_aspect,
            self.technological_aspect,
            self.financial_aspect,
            self.socio_economic_aspect,
            self.environmental_aspect,
            self.management_aspect,
        ]
        optional_fields = [
            self.profit_status,
            self.organization_type,
            self.enterprise_type,
        ]
        return self._validate_fields(required_fields, optional_fields)

    def _validate_fields(self, required: list, optional: list) -> bool:
        return all(r is not None for r in required)

    def get_errors(self) -> list[str]:
        """
        Validate the project details and return all validation errors.
        """
        errors = []
        if self.profit_status is None:
            errors.append("Invalid profit_status")

        if self.organization_type is None:
            errors.append("Invalid organization_type")

        if self.enterprise_type is None:
            errors.append("Invalid enterprise_type")

        if self.total_project_cost is None:
            errors.append("Invalid total_project_cost")

        if self.ifund is None or self.ifund < 0:
            errors.append("Invalid ifund")

        if self.proponent_equity is None or self.proponent_equity < 0:
            errors.append("Invalid proponent_equity")

        if self.marketing_aspect is None:
            errors.append("Invalid marketing_aspect")

        if self.technological_aspect is None:
            errors.append("Invalid technological_aspect")

        if self.financial_aspect is None:
            errors.append("Invalid financial_aspect")

        if self.management_aspect is None:
            errors.append("Invalid management_aspect")

        if self.socio_economic_aspect is None:
            errors.append("Invalid socio_economic_aspect")

        if self.environmental_aspect is None:
            errors.append("Invalid environmental_aspect")

        return errors

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            "filename": self.filename,
            "proponent_name": self.proponent_name,
            "proponent_address": self.proponent_address,
            "proponent_email": self.proponent_email,
            "proponent_contact_number": self.proponent_contact_number,
            "project_title": self.project_title,
            "profit_status": self.profit_status,
            "organization_type": self.organization_type,
            "enterprise_type": self.enterprise_type,
            "sector": self.sector,
            "years_operated": self.years_operated,
            "total_workers": self.total_workers,
            "ifund": self.ifund,
            "total_project_cost": self.total_project_cost,
            "proponent_equity": self.proponent_equity,
            "marketing_aspect": self.marketing_aspect,
            "technological_aspect": self.technological_aspect,
            "financial_aspect": self.financial_aspect,
            "management_aspect": self.management_aspect,
            "socio_economic_aspect": self.socio_economic_aspect,
            "environmental_aspect": self.environmental_aspect,
        }
