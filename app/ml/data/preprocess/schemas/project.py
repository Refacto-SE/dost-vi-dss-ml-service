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
        )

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
