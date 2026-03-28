"""Configuration for refund label extraction."""

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class LabelingConfig:
    """
    Configuration for extracting refund labels from an Excel workbook.

    Attributes:
        sheet_name: Name of the target sheet in the workbook.
        header_row: 0-indexed row number where column headers are located.
            Default is 2 (third row in the spreadsheet).
        identifier_mapping: Dictionary mapping valid Excel column names to the target cleaned CSV column.
        rate_column: Column containing the Rate of Refund (target label).
        status_column: Column containing the Status of Refund.
        duplicate_strategy: How to handle duplicate identifiers.
            - "last": keep the last occurrence (default)
            - "first": keep the first occurrence
            - "flag": keep all but add a `is_duplicate` flag column
        data_filename: Name of the intermediate CSV file for cleaned data.
        output_dir: Directory where the labeled CSV will be saved.
    """

    sheet_name: str = "Refund"
    header_row: int | None = None
    identifier_mapping: dict[str, str] = field(
        default_factory=lambda: {
            "Project Title": "project_title",
            "Beneficiaries": "proponent_name",
        }
    )
    rate_column: str = "Rate of Refund [B/(B+C)]"
    status_column: str = "Status of Refund"
    duplicate_strategy: str = "last"
    data_filename: str = "data.csv"
    output_dir: Path | None = None
    target_identifier_col: str = "identifier"
    target_rate_col: str = "rate_of_refund"
    target_status_col: str = "status_of_refund"
    target_join_hint_col: str = "_target_join_col"

    def __post_init__(self):
        valid_strategies = {"last", "first", "flag"}
        if self.duplicate_strategy not in valid_strategies:
            raise ValueError(
                f"Invalid duplicate_strategy '{self.duplicate_strategy}'. "
                f"Must be one of: {valid_strategies}"
            )


def get_default_config() -> LabelingConfig:
    """Get the default labeling configuration."""
    from .utils import OUTPUT_CSV_DIR

    return LabelingConfig(output_dir=OUTPUT_CSV_DIR)
