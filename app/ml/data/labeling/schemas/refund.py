"""Schema for refund label records."""

from dataclasses import dataclass, field


@dataclass
class RefundRecord:
    """
    Represents a single refund label record extracted from the workbook.

    Attributes:
        identifier: The proposal title (maps to proponent_name).
        rate_of_refund: The Rate of Refund value (target label).
        status_of_refund: The Status of Refund value.
        is_duplicate: Whether this record has duplicate identifiers.
        validation_errors: List of issues found during validation.
    """

    identifier: str | None = None
    rate_of_refund: float | None = None
    status_of_refund: str | None = None
    is_duplicate: bool = False
    validation_errors: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        """A record is valid if it has an identifier and a rate of refund."""
        return (
            self.identifier is not None
            and self.identifier != ""
            and self.rate_of_refund is not None
            and len(self.validation_errors) == 0
        )

    def to_dict(self) -> dict:
        """Convert to dictionary for CSV serialization."""
        return {
            "identifier": self.identifier,
            "rate_of_refund": self.rate_of_refund,
            "status_of_refund": self.status_of_refund,
        }
