from dataclasses import dataclass


@dataclass
class ProjectDetails:
    """Schema for extracted project details"""

    choices: list[str]
    years_operated: int
    total_workers: int
    ifund: float
    total_project_cost: float
    proponent_equity: float
    marketing_aspect: str
    technological_aspect: str
    financial_aspect: str

    @property
    def is_valid(self) -> bool:
        """Check if extracted data is valid"""
        return (
            self.total_project_cost > 0
            and self.ifund >= 0
            and self.proponent_equity >= 0
            and len(self.choices) != 0
            and self.marketing_aspect != ""
            and self.technological_aspect != ""
            and self.financial_aspect != ""
        )

    def validate(self) -> list[str]:
        """
        Validate the project details and return all validation errors.
        """
        errors = []

        if self.total_project_cost <= 0:
            errors.append("Invalid total_project_cost")

        if self.ifund < 0:
            errors.append("Invalid ifund")

        if self.proponent_equity < 0:
            errors.append("Invalid proponent_equit")

        if len(self.choices) == 0:
            errors.append("Invalid choices")

        if not self.marketing_aspect:
            errors.append("Invalid marketing_aspect")

        if not self.technological_aspect:
            errors.append("Invalid technological_aspect")

        if not self.financial_aspect:
            errors.append("Invalid financial_aspect")

        return errors

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            "choices": self.choices,
            "years_operated": self.years_operated,
            "total_workers": self.total_workers,
            "ifund": self.ifund,
            "total_project_cost": self.total_project_cost,
            "proponent_equity": self.proponent_equity,
            "marketing_aspect": self.marketing_aspect,
            "technological_aspect": self.technological_aspect,
            "financial_aspect": self.financial_aspect,
        }
