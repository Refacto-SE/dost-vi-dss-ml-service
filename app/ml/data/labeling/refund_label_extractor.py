"""Core refund label extraction from Excel workbooks."""

import logging
from pathlib import Path

import pandas as pd

from .config import LabelingConfig, get_default_config

logger = logging.getLogger(__name__)


class RefundLabelExtractor:
    """
    Extracts refund labels from an Excel workbook's Refund sheet
    and produces a clean, labeled dataset for model training.

    Usage:
        extractor = RefundLabelExtractor(config)
        clean_df = extractor.extract(paths)
    """

    def __init__(self, config: LabelingConfig | None = None):
        self.config = config or get_default_config()

    def extract(
        self, excel_paths: list[Path] | list[str] | Path | str
    ) -> pd.DataFrame | None:
        """
        Run the full extraction pipeline across all workbooks.

        Returns:
            A clean DataFrame, or None if no valid records were found.
        """
        if isinstance(excel_paths, (str, Path)):
            paths = [Path(excel_paths)]
        else:
            paths = [Path(p) for p in excel_paths]

        logger.info(f"Starting refund label extraction from {len(paths)} workbooks")

        try:
            processed_dfs = []
            for path in paths:
                try:
                    self._validate_workbook(path)
                    read_result = self._read_refund_sheet(path)
                    if read_result is not None:
                        raw_df, source_id_col, target_join_col = read_result
                        clean_df = self._extract_columns(
                            raw_df, source_id_col, target_join_col
                        )
                        clean_df = self._validate_records(clean_df)
                        processed_dfs.append(clean_df)
                except Exception as e:
                    logger.warning(f"Skipping {path.name}: {e}")

            if not processed_dfs:
                raise ValueError(
                    "No valid records found in any of the provided workbooks"
                )

            final_clean_df = pd.concat(processed_dfs, ignore_index=True)
            final_clean_df = self._handle_duplicates(final_clean_df)

            if final_clean_df is not None:
                logger.info(
                    f"Extraction completed: {len(final_clean_df)} clean records"
                )
            return final_clean_df

        except Exception as e:
            logger.error(f"Refund label extraction failed: {e}", exc_info=True)
            return None

    def _validate_workbook(self, path: Path) -> None:
        """Validate that the workbook exists and contains the target sheet."""
        if not path.exists():
            raise FileNotFoundError(f"Excel workbook not found: {path}")

        if path.suffix not in {".xlsx", ".xlsm"}:
            raise ValueError(
                f"Unsupported file format '{path.suffix}'. Expected .xlsx or .xlsm"
            )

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

    def _find_header_row(self, path: Path, max_rows_to_check: int = 50) -> int | None:
        """Automatically detect the row index containing the expected target columns."""
        df_preview = pd.read_excel(
            path,
            sheet_name=self.config.sheet_name,
            header=None,
            nrows=max_rows_to_check,
            engine="openpyxl",
        )

        required_cols = {
            str(self.config.rate_column).lower(),
            str(self.config.status_column).lower(),
        }

        allowed_id_cols = {
            str(k).lower() for k in self.config.identifier_mapping.keys()
        }

        for idx, row in df_preview.iterrows():
            row_values = {str(val).strip().lower() for val in row if pd.notna(val)}

            has_id_col = bool(allowed_id_cols.intersection(row_values))

            if required_cols.issubset(row_values) and has_id_col:
                return int(str(idx))

        return None

    def _read_refund_sheet(self, path: Path) -> tuple[pd.DataFrame, str, str] | None:
        """Read the Refund sheet into a DataFrame and return it with the found identifier column and target join hint."""
        header_row = self.config.header_row
        if header_row is None:
            header_row = self._find_header_row(path)
            if header_row is None:
                logger.warning(
                    f"Could not automatically detect header row in {path.name}"
                )
                return None

        # Determine which identifier column actually exists in the sheet
        df_columns_preview = pd.read_excel(
            path,
            sheet_name=self.config.sheet_name,
            header=header_row,
            nrows=0,
            engine="openpyxl",
        ).columns

        matched_id_col = None
        target_join_col = None
        for col_name in df_columns_preview:
            # Check against the mapping
            col_name_lower = str(col_name).strip().lower()
            for key_cand, tgt_join in self.config.identifier_mapping.items():
                if col_name_lower == str(key_cand).strip().lower():
                    matched_id_col = col_name
                    target_join_col = tgt_join
                    break
            if matched_id_col:
                break

        if not matched_id_col or not target_join_col:
            logger.warning(
                f"Missing required identifier column in {path.name}. "
                f"Looked for any of: {list(self.config.identifier_mapping.keys())}"
            )
            return None

        df = pd.read_excel(
            path,
            sheet_name=self.config.sheet_name,
            header=header_row,
            usecols=[
                matched_id_col,
                self.config.rate_column,
                self.config.status_column,
            ],
            engine="openpyxl",
        )
        logger.info(
            f"Read {len(df)} rows from "
            f"'{self.config.sheet_name}' sheet (header at row {header_row + 1}) in {path.name}. Using identifier: {matched_id_col} -> {target_join_col}"
        )

        return df, str(matched_id_col), target_join_col

    def _extract_columns(
        self, raw_df: pd.DataFrame, source_id_col: str, target_join_col: str
    ) -> pd.DataFrame:
        """Extract and rename relevant columns."""
        if raw_df is None or raw_df.empty:
            raise ValueError(
                "Raw dataframe not loaded or is empty. Run extraction first."
            )

        clean_df = raw_df[
            [
                source_id_col,
                self.config.rate_column,
                self.config.status_column,
            ]
        ].copy()

        clean_df = clean_df.rename(
            columns={
                source_id_col: self.config.target_identifier_col,
                self.config.rate_column: self.config.target_rate_col,
                self.config.status_column: self.config.target_status_col,
            }
        )

        clean_df[self.config.target_rate_col] = (
            pd.to_numeric(clean_df[self.config.target_rate_col], errors="coerce") * 100
        )

        # Append hint so merger knows what column in data.csv this record should map to!
        clean_df[self.config.target_join_hint_col] = target_join_col

        logger.info(f"Extracted {len(clean_df)} records with target columns")
        return clean_df

    def _handle_duplicates(self, clean_df: pd.DataFrame) -> pd.DataFrame:
        """Handle duplicate identifiers according to the configured strategy."""
        if clean_df is None or clean_df.empty:
            return clean_df

        duplicated_mask = clean_df.duplicated(
            subset=[self.config.target_identifier_col], keep=False
        )
        dup_count = duplicated_mask.sum()

        if dup_count == 0:
            logger.info("No duplicate identifiers found")
            return clean_df

        logger.warning(f"Found {dup_count} rows with duplicate identifiers")

        strategy = self.config.duplicate_strategy

        if strategy == "last":
            clean_df = clean_df.drop_duplicates(
                subset=[self.config.target_identifier_col], keep="last"
            )
            logger.info("Kept last occurrence for duplicate identifiers")

        elif strategy == "first":
            clean_df = clean_df.drop_duplicates(
                subset=[self.config.target_identifier_col], keep="first"
            )
            logger.info("Kept first occurrence for duplicate identifiers")

        elif strategy == "flag":
            clean_df["is_duplicate"] = duplicated_mask
            logger.info("Flagged duplicate identifiers (all records kept)")

        return clean_df

    def _validate_records(self, clean_df: pd.DataFrame) -> pd.DataFrame:
        """Drop unmatchable rows and log data quality warnings."""
        if clean_df is None or clean_df.empty:
            return clean_df

        initial_count = len(clean_df)

        missing_id_mask = clean_df[self.config.target_identifier_col].isna() | (
            clean_df[self.config.target_identifier_col].astype(str).str.strip() == ""
        )
        if missing_id_mask.sum() > 0:
            logger.warning(
                f"Dropping {missing_id_mask.sum()} records with missing identifiers"
            )

        missing_rate_count = clean_df[self.config.target_rate_col].isna().sum()
        if missing_rate_count > 0:
            logger.warning(
                f"Found {missing_rate_count} records with missing Rate of Refund — "
                "keeping for status merge"
            )

        # Only drop rows with no identifier — they can't be matched.
        clean_df = clean_df[~missing_id_mask].reset_index(drop=True)

        removed = initial_count - len(clean_df)
        if removed > 0:
            logger.info(
                f"Removed {removed} unidentifiable records. Remaining: {len(clean_df)}"
            )

        return clean_df
