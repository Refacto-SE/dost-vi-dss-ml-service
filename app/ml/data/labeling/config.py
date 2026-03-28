"""Configuration for refund label extraction."""

from dataclasses import dataclass


@dataclass
class LabelingConfig:
    """
    Configuration for extracting refund labels from an Excel workbook.

    Attributes:
        sheet_name: Name of the target sheet in the workbook.
        header_row: 0-indexed row number where column headers are located.
            Default is 2 (third row in the spreadsheet).
        identifier_column: Column used to identify proposals (maps to proponent_name).
        rate_column: Column containing the Rate of Refund (target label).
        status_column: Column containing the Status of Refund.
        duplicate_strategy: How to handle duplicate identifiers.
            - "last": keep the last occurrence (default)
            - "first": keep the first occurrence
            - "flag": keep all but add a `is_duplicate` flag column
        data_filename: Name of the intermediate CSV file for cleaned data.
    """

    sheet_name: str = "Refund"
    header_row: int = 5
    identifier_column: str = "Project Title"
    rate_column: str = "Rate of Refund [B/(B+C)]"
    status_column: str = "Status of Refund"
    duplicate_strategy: str = "last"
    data_filename: str = "data.csv"

    def __post_init__(self):
        valid_strategies = {"last", "first", "flag"}
        if self.duplicate_strategy not in valid_strategies:
            raise ValueError(
                f"Invalid duplicate_strategy '{self.duplicate_strategy}'. "
                f"Must be one of: {valid_strategies}"
            )


def get_default_config() -> LabelingConfig:
    """Get the default labeling configuration."""
    return LabelingConfig()
