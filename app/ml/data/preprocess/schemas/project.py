from dataclasses import dataclass
from typing import List


@dataclass
class ProjectDetails:
    """Schema for extracted project details"""

    choices: List[str]
    years_operated: int
    total_workers: int
    ifund: float
    total_project_cost: float
    proponent_equity: float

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
        }
