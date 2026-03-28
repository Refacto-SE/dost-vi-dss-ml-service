"""Core refund label extraction from Excel workbooks."""

import logging
import re
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Optional

import pandas as pd

from .config import LabelingConfig, get_default_config
from .schemas.refund import RefundRecord

logger = logging.getLogger(__name__)


def _normalize_column_name(column_name: str) -> str:
    """Normalize a column name for tolerant matching."""
    return "".join(ch for ch in str(column_name).lower() if ch.isalnum())


def _normalize_identifier(value: Any) -> str:
    """Normalize identifier values for resilient merges."""
    if pd.isna(value):
        return ""
    normalized = " ".join(str(value).strip().lower().split())
    normalized = re.sub(r"[^a-z0-9\s]", " ", normalized)
    return " ".join(normalized.split())


def _best_fuzzy_match(target: str, choices: list[str], min_ratio: float) -> str | None:
    """Find the best fuzzy match for a target string from a list of choices."""
    best_choice: str | None = None
    best_ratio = 0.0
    for choice in choices:
        ratio = SequenceMatcher(None, target, choice).ratio()
        if ratio > best_ratio:
            best_ratio = ratio
            best_choice = choice
    if best_choice is None or best_ratio < min_ratio:
        return None
    return best_choice


class RefundLabelExtractor:
    """
    Extracts refund labels from an Excel workbook's Refund sheet
    and produces a clean, labeled dataset for model training.

    Usage:
        with RefundLabelExtractor("path/to/workbook.xlsx") as extractor:
            df = extractor.extract()
            if df is not None:
                extractor.save()
    """

    def __init__(
        self,
        excel_path: str | Path | list[str | Path] | list[Path],
        config: LabelingConfig | None = None,
    ):
        if isinstance(excel_path, list):
            self.excel_paths = [Path(p) for p in excel_path]
        else:
            self.excel_paths = [Path(excel_path)]

        self.config = config or get_default_config()
        self._raw_df: Optional[pd.DataFrame] = None
        self._clean_df: Optional[pd.DataFrame] = None
        self._flagged_records: list[RefundRecord] = []

    # ── Public API ──────────────────────────────────────────────────────

    def extract(self) -> Optional[pd.DataFrame]:
        """
        Run the full extraction pipeline across all workbooks.

        Returns:
            Clean DataFrame with identifier, rate_of_refund, status_of_refund
            columns, or None on failure.
        """
        logger.info(
            f"Starting refund label extraction from {len(self.excel_paths)} workbooks"
        )

        try:
            raw_dfs = []
            for path in self.excel_paths:
                try:
                    self._validate_workbook(path)
                    df = self._read_refund_sheet(path)
                    if df is not None:
                        raw_dfs.append(df)
                except Exception as e:
                    logger.warning(f"Skipping {path.name}: {e}")

            if not raw_dfs:
                raise ValueError(
                    "No valid records found in any of the provided workbooks"
                )

            self._raw_df = pd.concat(raw_dfs, ignore_index=True)
            self._extract_columns()
            self._handle_duplicates()
            self._validate_records()

            if self._clean_df is not None:
                logger.info(
                    f"Extraction completed. "
                    f"Clean records: {len(self._clean_df)}, "
                    f"Flagged records: {len(self._flagged_records)}"
                )
            return self._clean_df

        except Exception as e:
            logger.error(
                f"Refund label extraction failed: {e}",
                exc_info=True,
            )
            return None

    def save(self, output_path: Path | None = None) -> None:
        """Merge the extracted labels into the existing cleaned data CSV and save."""
        if self._clean_df is None:
            logger.warning("No clean data to save. Run extract() first.")
            return

        from .utils import OUTPUT_CSV_DIR

        OUTPUT_CSV_DIR.mkdir(parents=True, exist_ok=True)

        if output_path is None:
            output_path = OUTPUT_CSV_DIR / "labeled.csv"

        # Load the cleaned data CSV
        cleaned_csv_path = OUTPUT_CSV_DIR / self.config.data_filename
        if not cleaned_csv_path.exists():
            logger.error(f"Intermediate clean dataset not found: {cleaned_csv_path}")
            return

        logger.info(f"Merging extracted labels into {cleaned_csv_path.name}")
        output_df = pd.read_csv(cleaned_csv_path)

        source_key_col = self._resolve_cleaned_data_identifier_column(output_df)
        logger.info(
            f"Using '{source_key_col}' as cleaned-data identifier column for merge"
        )

        # Drop columns if they already exist to avoid _x / _y suffixes on merge
        for col in ["rate_of_refund", "status_of_refund"]:
            if col in output_df.columns:
                output_df = output_df.drop(columns=[col])

        # Normalize keys on both sides for resilient matching
        output_df["_merge_key"] = output_df[source_key_col].map(_normalize_identifier)

        label_df = self._clean_df[
            ["identifier", "rate_of_refund", "status_of_refund"]
        ].copy()
        label_df["_merge_key"] = label_df["identifier"].map(_normalize_identifier)
        label_df = label_df.drop(columns=["identifier"])
        label_df = label_df.drop_duplicates(subset=["_merge_key"], keep="last")

        # Merge new labels
        output_df = pd.merge(
            output_df,
            label_df,
            on="_merge_key",
            how="left",
        )

        # Fuzzy match for identifiers that do not exactly align
        missing_mask = (
            output_df["rate_of_refund"].isna() | output_df["status_of_refund"].isna()
        )
        if missing_mask.any() and not label_df.empty:
            label_keys = label_df["_merge_key"].tolist()
            label_lookup = label_df.set_index("_merge_key").to_dict("index")
            matched_count = 0

            for idx in output_df[missing_mask].index:
                key = output_df.at[idx, "_merge_key"]
                if not key:
                    continue
                match = _best_fuzzy_match(str(key), label_keys, min_ratio=0.88)
                if match is None:
                    continue
                labels = label_lookup.get(match)
                if labels is None:
                    continue
                output_df.at[idx, "rate_of_refund"] = labels.get("rate_of_refund")
                output_df.at[idx, "status_of_refund"] = labels.get("status_of_refund")
                matched_count += 1

            if matched_count:
                logger.info(
                    "Filled %s rows using fuzzy identifier matching", matched_count
                )

        # Drop temporary merge key
        output_df = output_df.drop(columns=["_merge_key"])

        # Reorder columns to keep target labels at the beginning
        target_cols = ["rate_of_refund", "status_of_refund"]
        ordered_target_cols = [col for col in target_cols if col in output_df.columns]
        remaining_cols = [
            col for col in output_df.columns if col not in ordered_target_cols
        ]
        output_df = output_df[ordered_target_cols + remaining_cols]

        output_df.to_csv(output_path, index=False)
        logger.info(f"Labeled dataset saved to {output_path}")

        # Save flagged records if any
        if self._flagged_records:
            flagged_path = output_path.with_name(
                f"{output_path.stem}_flagged{output_path.suffix}"
            )
            flagged_df = pd.DataFrame([r.to_dict() for r in self._flagged_records])
            flagged_df.to_csv(flagged_path, index=False)
            logger.info(
                f"Flagged {len(self._flagged_records)} records saved to {flagged_path}"
            )

    def _resolve_cleaned_data_identifier_column(self, cleaned_df: pd.DataFrame) -> str:
        """Resolve the identifier-like column in cleaned data used for label mapping."""
        candidate_order = [
            "project_title",
            "identifier",
            "proponent",
            "applicant_name",
            "name",
        ]
        normalized_to_original = {
            _normalize_column_name(col): str(col) for col in cleaned_df.columns
        }

        for candidate in candidate_order:
            normalized_candidate = _normalize_column_name(candidate)
            if normalized_candidate in normalized_to_original:
                return normalized_to_original[normalized_candidate]

        available_columns = ", ".join(str(c) for c in cleaned_df.columns)
        raise ValueError(
            "Could not find an identifier column in cleaned data CSV for label mapping. "
            f"Expected one of: {candidate_order}. Available columns: {available_columns}"
        )

    # ── Internal Pipeline Steps ─────────────────────────────────────────

    def _validate_workbook(self, path: Path) -> None:
        """Validate that the workbook exists and contains the target sheet."""
        if not path.exists():
            raise FileNotFoundError(f"Excel workbook not found: {path}")

        if path.suffix not in {".xlsx", ".xls"}:
            raise ValueError(
                f"Unsupported file format '{path.suffix}'. Expected .xlsx or .xls"
            )

        # Check if the sheet exists
        xl = pd.ExcelFile(path, engine="openpyxl")
        if self.config.sheet_name not in xl.sheet_names:
            available = ", ".join(str(s) for s in xl.sheet_names)
            raise ValueError(
                f"Sheet '{self.config.sheet_name}' not found in workbook. "
                f"Available sheets: {available}"
            )
        xl.close()
        logger.info(
            f"Workbook validated: sheet '{self.config.sheet_name}' found in {path.name}"
        )

    def _read_refund_sheet(self, path: Path) -> Optional[pd.DataFrame]:
        """Read the Refund sheet into a DataFrame."""
        df = pd.read_excel(
            path,
            sheet_name=self.config.sheet_name,
            header=self.config.header_row,
            engine="openpyxl",
        )
        logger.info(
            f"Read {len(df)} rows from "
            f"'{self.config.sheet_name}' sheet (header at row {self.config.header_row + 1}) in {path.name}"
        )

        # Validate required columns exist
        required_cols = {
            self.config.identifier_column,
            self.config.rate_column,
            self.config.status_column,
        }
        actual_cols = set(df.columns)
        missing = required_cols - actual_cols

        if missing:
            # Convert columns to strings before sorting to avoid TypeError with mixed types
            str_cols = [str(c) for c in actual_cols if pd.notna(c)]
            available = ", ".join(sorted(str_cols))
            logger.warning(
                f"Missing required columns in {path.name}: {missing}. "
                f"Available columns: {available}"
            )
            return None

        return df

    def _extract_columns(self) -> None:
        """Extract and rename relevant columns."""
        if self._raw_df is None or self._raw_df.empty:
            raise ValueError(
                "Raw dataframe not loaded or is empty. Run extraction first."
            )

        self._clean_df = self._raw_df[
            [
                self.config.identifier_column,
                self.config.rate_column,
                self.config.status_column,
            ]
        ].copy()

        self._clean_df = self._clean_df.rename(
            columns={
                self.config.identifier_column: "identifier",
                self.config.rate_column: "rate_of_refund",
                self.config.status_column: "status_of_refund",
            }
        )

        # Normalize rate_of_refund to numeric
        self._clean_df["rate_of_refund"] = pd.to_numeric(
            self._clean_df["rate_of_refund"], errors="coerce"
        )

        logger.info(f"Extracted {len(self._clean_df)} records with target columns")

    def _handle_duplicates(self) -> None:
        """Handle duplicate identifiers according to the configured strategy."""
        if self._clean_df is None:
            return

        duplicated_mask = self._clean_df.duplicated(subset=["identifier"], keep=False)
        dup_count = duplicated_mask.sum()

        if dup_count == 0:
            logger.info("No duplicate identifiers found")
            return

        logger.warning(f"Found {dup_count} rows with duplicate identifiers")

        strategy = self.config.duplicate_strategy

        if strategy == "last":
            self._clean_df = self._clean_df.drop_duplicates(
                subset=["identifier"], keep="last"
            )
            logger.info("Kept last occurrence for duplicate identifiers")

        elif strategy == "first":
            self._clean_df = self._clean_df.drop_duplicates(
                subset=["identifier"], keep="first"
            )
            logger.info("Kept first occurrence for duplicate identifiers")

        elif strategy == "flag":
            self._clean_df["is_duplicate"] = duplicated_mask
            logger.info("Flagged duplicate identifiers (all records kept)")

    def _validate_records(self) -> None:
        """Validate records and flag problematic ones."""
        if self._clean_df is None:
            return

        initial_count = len(self._clean_df)

        # Detect missing identifiers
        missing_id_mask = self._clean_df["identifier"].isna() | (
            self._clean_df["identifier"].astype(str).str.strip() == ""
        )
        missing_id_count = missing_id_mask.sum()
        if missing_id_count > 0:
            logger.warning(f"Found {missing_id_count} records with missing identifiers")
            for _, row in self._clean_df[missing_id_mask].iterrows():
                self._flagged_records.append(
                    RefundRecord(
                        identifier=None,
                        rate_of_refund=row.get("rate_of_refund"),
                        status_of_refund=row.get("status_of_refund"),
                        validation_errors=["Missing identifier"],
                    )
                )

        # Detect missing refund rates
        missing_rate_mask = self._clean_df["rate_of_refund"].isna()
        missing_rate_count = missing_rate_mask.sum()
        if missing_rate_count > 0:
            logger.warning(
                f"Found {missing_rate_count} records with missing Rate of Refund"
            )
            for _, row in self._clean_df[
                missing_rate_mask & ~missing_id_mask
            ].iterrows():
                self._flagged_records.append(
                    RefundRecord(
                        identifier=row.get("identifier"),
                        rate_of_refund=None,
                        status_of_refund=row.get("status_of_refund"),
                        validation_errors=["Missing rate_of_refund"],
                    )
                )

        # Remove invalid records from clean dataset
        invalid_mask = missing_id_mask | missing_rate_mask
        self._clean_df = self._clean_df[~invalid_mask].reset_index(drop=True)

        removed = initial_count - len(self._clean_df)
        if removed > 0:
            logger.info(
                f"Removed {removed} invalid records. Remaining: {len(self._clean_df)}"
            )

    # ── Context Manager ─────────────────────────────────────────────────

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        return False
