"""Tests for refund label extraction from Excel workbooks."""

import pytest
import pandas as pd
from pathlib import Path

from app.ml.data.labeling.config import LabelingConfig
from app.ml.data.labeling.label_merger import LabelMerger
from app.ml.data.labeling.refund_label_extractor import RefundLabelExtractor


# ── Helpers ─────────────────────────────────────────────────────────────


def _make_workbook(data: dict, path: Path, sheet_name: str = "Refund") -> Path:
    """Write a dict of column data to an Excel workbook."""
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        pd.DataFrame(data).to_excel(writer, sheet_name=sheet_name, index=False)
    return path


# ── Fixtures ────────────────────────────────────────────────────────────


@pytest.fixture
def config() -> LabelingConfig:
    return LabelingConfig(
        header_row=0,
        rate_column="Rate of Refund",
        status_column="Status of Refund",
        identifier_mapping={"Beneficiaries": "proponent_name"},
    )


@pytest.fixture
def valid_workbook(tmp_path, config) -> Path:
    return _make_workbook(
        {
            "Beneficiaries": ["Project A", "Project B", "Project C"],
            "Rate of Refund": [0.85, 0.92, 0.78],
            "Status of Refund": ["Complete", "Ongoing", "Complete"],
        },
        tmp_path / "valid.xlsx",
    )


@pytest.fixture
def workbook_with_duplicates(tmp_path) -> Path:
    return _make_workbook(
        {
            "Beneficiaries": ["Project A", "Project B", "Project A"],
            "Rate of Refund": [0.85, 0.92, 0.95],
            "Status of Refund": ["Complete", "Ongoing", "Complete"],
        },
        tmp_path / "duplicates.xlsx",
    )


@pytest.fixture
def workbook_with_missing_data(tmp_path) -> Path:
    return _make_workbook(
        {
            "Beneficiaries": ["Project A", None, "Project C", "Project D"],
            "Rate of Refund": [0.85, 0.92, None, 0.78],
            "Status of Refund": ["Complete", "Ongoing", "Complete", "Pending"],
        },
        tmp_path / "missing.xlsx",
    )


@pytest.fixture
def workbook_no_refund_sheet(tmp_path) -> Path:
    return _make_workbook(
        {"Col1": [1, 2], "Col2": [3, 4]},
        tmp_path / "no_refund.xlsx",
        sheet_name="OtherSheet",
    )


@pytest.fixture
def workbook_missing_columns(tmp_path) -> Path:
    return _make_workbook(
        {"Beneficiaries": ["Project A"], "Some Other Column": [123]},
        tmp_path / "missing_cols.xlsx",
    )


# ── Tests ───────────────────────────────────────────────────────────────


class TestValidExtraction:
    """Happy path — valid workbook with all required columns."""

    def test_extract_returns_dataframe(self, valid_workbook, config):
        result = RefundLabelExtractor(config).extract([valid_workbook])
        assert result is not None
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 3

    def test_extract_has_correct_columns(self, valid_workbook, config):
        result = RefundLabelExtractor(config).extract([valid_workbook])
        assert result is not None
        assert {"identifier", "rate_of_refund", "status_of_refund"}.issubset(
            result.columns
        )

    def test_extract_values_match(self, valid_workbook, config):
        result = RefundLabelExtractor(config).extract([valid_workbook])
        assert result is not None
        assert result["identifier"].tolist() == ["Project A", "Project B", "Project C"]
        assert result["rate_of_refund"].tolist() == pytest.approx([85, 92, 78])
        assert result["status_of_refund"].tolist() == [
            "Complete",
            "Ongoing",
            "Complete",
        ]


class TestMissingSheet:
    """Sheet named 'Refund' is absent from the workbook."""

    def test_missing_sheet_returns_none(self, workbook_no_refund_sheet, config):
        assert RefundLabelExtractor(config).extract([workbook_no_refund_sheet]) is None


class TestMissingColumns:
    """Required rate/status columns are absent from the sheet."""

    def test_missing_columns_returns_none(self, workbook_missing_columns, config):
        assert RefundLabelExtractor(config).extract([workbook_missing_columns]) is None


class TestMissingData:
    """Rows with missing identifiers or rates."""

    def test_missing_identifier_row_excluded(self, workbook_with_missing_data, config):
        result = RefundLabelExtractor(config).extract([workbook_with_missing_data])
        assert result is not None
        assert None not in result["identifier"].tolist()
        # Row with None identifier dropped; row with None rate kept
        assert {"Project A", "Project C", "Project D"}.issubset(
            set(result["identifier"])
        )

    def test_missing_rate_row_kept(self, workbook_with_missing_data, config):
        result = RefundLabelExtractor(config).extract([workbook_with_missing_data])
        assert result is not None
        assert "Project C" in result["identifier"].tolist()
        project_c = result[result["identifier"] == "Project C"]
        assert pd.isna(project_c.iloc[0]["rate_of_refund"])
        assert project_c.iloc[0]["status_of_refund"] == "Complete"


class TestDuplicateStrategies:
    """Duplicate identifier handling."""

    def _config(self, strategy: str) -> LabelingConfig:
        return LabelingConfig(
            header_row=0,
            rate_column="Rate of Refund",
            status_column="Status of Refund",
            identifier_mapping={"Beneficiaries": "proponent_name"},
            duplicate_strategy=strategy,
        )

    def test_last_strategy_keeps_last(self, workbook_with_duplicates):
        result = RefundLabelExtractor(self._config("last")).extract(
            [workbook_with_duplicates]
        )
        assert result is not None
        row = result[result["identifier"] == "Project A"]
        assert len(row) == 1
        assert row.iloc[0]["rate_of_refund"] == pytest.approx(95)

    def test_first_strategy_keeps_first(self, workbook_with_duplicates):
        result = RefundLabelExtractor(self._config("first")).extract(
            [workbook_with_duplicates]
        )
        assert result is not None
        row = result[result["identifier"] == "Project A"]
        assert len(row) == 1
        assert row.iloc[0]["rate_of_refund"] == pytest.approx(85)

    def test_flag_strategy_keeps_all(self, workbook_with_duplicates):
        result = RefundLabelExtractor(self._config("flag")).extract(
            [workbook_with_duplicates]
        )
        assert result is not None
        assert len(result) == 3


class TestLabelMerger:
    """LabelMerger merges extracted labels into the cleaned CSV."""

    def test_merge_produces_labeled_csv(self, valid_workbook, tmp_path, config):
        (tmp_path / config.data_filename).write_text(
            "proponent_name,some_feature\nProject A,1\nProject B,2\nNo-Match,3\n"
        )
        config.output_dir = tmp_path
        output_path = tmp_path / "labeled.csv"

        clean_df = RefundLabelExtractor(config).extract([valid_workbook])
        assert clean_df is not None

        LabelMerger(config).merge_and_save(clean_df, output_path)

        result = pd.read_csv(output_path)
        assert {"rate_of_refund", "status_of_refund"}.issubset(result.columns)

    def test_merge_fills_matched_rows(self, valid_workbook, tmp_path, config):
        (tmp_path / config.data_filename).write_text(
            "proponent_name\nProject A\nProject B\n"
        )
        config.output_dir = tmp_path
        output_path = tmp_path / "labeled.csv"

        clean_df = RefundLabelExtractor(config).extract([valid_workbook])
        assert clean_df is not None
        LabelMerger(config).merge_and_save(clean_df, output_path)

        result = pd.read_csv(output_path)
        a = result[result["proponent_name"] == "Project A"]
        assert a.iloc[0]["rate_of_refund"] == pytest.approx(85)

    def test_unmatched_rows_have_null_labels(self, valid_workbook, tmp_path, config):
        (tmp_path / config.data_filename).write_text("proponent_name\nNo-Match\n")
        config.output_dir = tmp_path
        output_path = tmp_path / "labeled.csv"

        clean_df = RefundLabelExtractor(config).extract([valid_workbook])
        assert clean_df is not None
        LabelMerger(config).merge_and_save(clean_df, output_path)

        result = pd.read_csv(output_path)
        assert pd.isna(result.iloc[0]["rate_of_refund"])
