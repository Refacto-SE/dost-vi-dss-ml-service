"""Tests for refund label extraction from Excel workbooks."""

import pytest
import pandas as pd
from pathlib import Path
from unittest.mock import patch

from app.ml.data.labeling.config import LabelingConfig
from app.ml.data.labeling.refund_label_extractor import RefundLabelExtractor
from app.ml.data.labeling.schemas.refund import RefundRecord


# ── Helpers ─────────────────────────────────────────────────────────────


def _create_test_workbook(
    data: dict,
    sheet_name: str = "Refund",
) -> Path:
    """Create a temporary Excel workbook in memory and write to /tmp."""
    df = pd.DataFrame(data)
    path = Path("/tmp/test_refund_workbook.xlsx")
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name=sheet_name, index=False)
    return path


def _create_multi_sheet_workbook(sheets: dict[str, dict]) -> Path:
    """Create a workbook with multiple sheets."""
    path = Path("/tmp/test_multi_sheet_workbook.xlsx")
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for sheet_name, data in sheets.items():
            pd.DataFrame(data).to_excel(writer, sheet_name=sheet_name, index=False)
    return path


# ── Fixtures ────────────────────────────────────────────────────────────


@pytest.fixture
def valid_workbook() -> Path:
    """Workbook with valid Refund sheet data."""
    return _create_test_workbook(
        {
            "Proposal Title": ["Project A", "Project B", "Project C"],
            "Rate of Refund": [0.85, 0.92, 0.78],
            "Status of Refund": ["Complete", "Ongoing", "Complete"],
        }
    )


@pytest.fixture
def workbook_with_duplicates() -> Path:
    """Workbook with duplicate proposal identifiers."""
    return _create_test_workbook(
        {
            "Proposal Title": ["Project A", "Project B", "Project A"],
            "Rate of Refund": [0.85, 0.92, 0.95],
            "Status of Refund": ["Complete", "Ongoing", "Complete"],
        }
    )


@pytest.fixture
def workbook_with_missing_data() -> Path:
    """Workbook with missing identifiers and rates."""
    return _create_test_workbook(
        {
            "Proposal Title": ["Project A", None, "Project C", "Project D"],
            "Rate of Refund": [0.85, 0.92, None, 0.78],
            "Status of Refund": ["Complete", "Ongoing", "Complete", "Pending"],
        }
    )


@pytest.fixture
def workbook_no_refund_sheet() -> Path:
    """Workbook without a Refund sheet."""
    return _create_test_workbook(
        {"Col1": [1, 2], "Col2": [3, 4]},
        sheet_name="OtherSheet",
    )


@pytest.fixture
def workbook_missing_columns() -> Path:
    """Workbook with Refund sheet but missing required columns."""
    return _create_test_workbook(
        {
            "Proposal Title": ["Project A"],
            "Some Other Column": [123],
        }
    )


@pytest.fixture
def default_config() -> LabelingConfig:
    return LabelingConfig(
        header_row=0, rate_column="Rate of Refund", identifier_column="Proposal Title"
    )


# ── Tests ───────────────────────────────────────────────────────────────


class TestValidExtraction:
    """Test the happy path — valid workbook with all columns."""

    def test_extract_returns_dataframe(self, valid_workbook, default_config):
        with RefundLabelExtractor(valid_workbook, default_config) as extractor:
            result = extractor.extract()

        assert result is not None
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 3

    def test_extract_has_correct_columns(self, valid_workbook, default_config):
        with RefundLabelExtractor(valid_workbook, default_config) as extractor:
            result = extractor.extract()

        assert result is not None
        assert list(result.columns) == [
            "identifier",
            "rate_of_refund",
            "status_of_refund",
        ]

    def test_extract_values_match(self, valid_workbook, default_config):
        with RefundLabelExtractor(valid_workbook, default_config) as extractor:
            result = extractor.extract()

        assert result is not None
        assert result["identifier"].tolist() == [
            "Project A",
            "Project B",
            "Project C",
        ]
        assert result["rate_of_refund"].tolist() == [0.85, 0.92, 0.78]
        assert result["status_of_refund"].tolist() == [
            "Complete",
            "Ongoing",
            "Complete",
        ]


class TestMissingSheet:
    """Test error handling when the Refund sheet is missing."""

    def test_missing_sheet_returns_none(self, workbook_no_refund_sheet, default_config):
        with RefundLabelExtractor(
            workbook_no_refund_sheet, default_config
        ) as extractor:
            result = extractor.extract()

        assert result is None


class TestMissingColumns:
    """Test error handling when required columns are missing."""

    def test_missing_columns_returns_none(
        self, workbook_missing_columns, default_config
    ):
        with RefundLabelExtractor(
            workbook_missing_columns, default_config
        ) as extractor:
            result = extractor.extract()

        assert result is None


class TestMissingData:
    """Test handling of missing identifiers and rates."""

    def test_missing_identifier_excluded(
        self, workbook_with_missing_data, default_config
    ):
        with RefundLabelExtractor(
            workbook_with_missing_data, default_config
        ) as extractor:
            result = extractor.extract()

        assert result is not None
        # Project with None identifier and project with None rate are excluded
        assert len(result) == 2
        assert "Project A" in result["identifier"].values
        assert "Project D" in result["identifier"].values

    def test_missing_rate_flagged(self, workbook_with_missing_data, default_config):
        with RefundLabelExtractor(
            workbook_with_missing_data, default_config
        ) as extractor:
            extractor.extract()

        # Should have flagged records for missing identifier and missing rate
        assert len(extractor._flagged_records) >= 1
        errors = [
            err for rec in extractor._flagged_records for err in rec.validation_errors
        ]
        assert any("Missing" in e for e in errors)


class TestDuplicateStrategies:
    """Test handling of duplicate identifiers."""

    def test_duplicate_last_strategy(self, workbook_with_duplicates):
        config = LabelingConfig(
            header_row=0,
            duplicate_strategy="last",
            rate_column="Rate of Refund",
            identifier_column="Proposal Title",
        )
        with RefundLabelExtractor(workbook_with_duplicates, config) as extractor:
            result = extractor.extract()

        assert result is not None
        project_a = result[result["identifier"] == "Project A"]
        assert len(project_a) == 1
        # Last occurrence of Project A has rate 0.95
        assert project_a.iloc[0]["rate_of_refund"] == 0.95

    def test_duplicate_first_strategy(self, workbook_with_duplicates):
        config = LabelingConfig(
            header_row=0,
            duplicate_strategy="first",
            rate_column="Rate of Refund",
            identifier_column="Proposal Title",
        )
        with RefundLabelExtractor(workbook_with_duplicates, config) as extractor:
            result = extractor.extract()

        assert result is not None
        project_a = result[result["identifier"] == "Project A"]
        assert len(project_a) == 1
        # First occurrence of Project A has rate 0.85
        assert project_a.iloc[0]["rate_of_refund"] == 0.85

    def test_duplicate_flag_strategy(self, workbook_with_duplicates):
        config = LabelingConfig(
            header_row=0,
            duplicate_strategy="flag",
            rate_column="Rate of Refund",
            identifier_column="Proposal Title",
        )
        with RefundLabelExtractor(workbook_with_duplicates, config) as extractor:
            result = extractor.extract()

        assert result is not None
        # All records kept, with is_duplicate column
        assert len(result) == 3
        assert "is_duplicate" in result.columns


class TestOutputFormat:
    """Test the output CSV format."""

    def test_save_creates_csv_and_merges(
        self, valid_workbook, default_config, tmp_path
    ):
        output_csv = tmp_path / "test_labeled_output.csv"
        intermediate_csv = tmp_path / default_config.data_filename

        # Mock intermediate data_cleaned.csv
        pd.DataFrame(
            {
                "proponent": ["Project A", "Project B", "Non-Refund Project"],
                "existing_feature": [1, 2, 3],
            }
        ).to_csv(intermediate_csv, index=False)

        # Patch OUTPUT_CSV_DIR in utils where it resides
        with patch("app.ml.data.labeling.utils.OUTPUT_CSV_DIR", tmp_path):
            with RefundLabelExtractor(valid_workbook, default_config) as extractor:
                extractor.extract()
                extractor.save(output_csv)

        assert output_csv.exists()
        saved_df = pd.read_csv(output_csv)

        # Check merged columns
        assert list(saved_df.columns) == [
            "rate_of_refund",
            "status_of_refund",
            "proponent",
            "existing_feature",
        ]

        # 3 rows total in intermediate CSV
        assert len(saved_df) == 3
        # Refund labels present
        assert (
            saved_df.loc[saved_df["proponent"] == "Project A", "rate_of_refund"].iloc[0]
            == 0.85
        )
        assert (
            saved_df.loc[saved_df["proponent"] == "Project B", "rate_of_refund"].iloc[0]
            == 0.92
        )
        # Non-refund project has NaN
        assert pd.isna(
            saved_df.loc[
                saved_df["proponent"] == "Non-Refund Project", "rate_of_refund"
            ].iloc[0]
        )


class TestRefundRecord:
    """Test the RefundRecord schema."""

    def test_valid_record(self):
        record = RefundRecord(
            identifier="Project A",
            rate_of_refund=0.85,
            status_of_refund="Complete",
        )
        assert record.is_valid is True

    def test_invalid_record_missing_id(self):
        record = RefundRecord(
            identifier=None,
            rate_of_refund=0.85,
            status_of_refund="Complete",
        )
        assert record.is_valid is False

    def test_invalid_record_missing_rate(self):
        record = RefundRecord(
            identifier="Project A",
            rate_of_refund=None,
            status_of_refund="Complete",
        )
        assert record.is_valid is False

    def test_to_dict(self):
        record = RefundRecord(
            identifier="Project A",
            rate_of_refund=0.85,
            status_of_refund="Complete",
        )
        d = record.to_dict()
        assert d == {
            "identifier": "Project A",
            "rate_of_refund": 0.85,
            "status_of_refund": "Complete",
        }
