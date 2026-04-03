"""CLI entry point for refund label extraction."""

import logging.config
import tomllib
from pathlib import Path

import typer

from .config import get_default_config
from .label_merger import LabelMerger
from .refund_label_extractor import RefundLabelExtractor
from .utils import EXCEL_DIR

logger = logging.getLogger(__name__)


def main(
    excel_path: str | None = None,
    data_path: str | None = None,
) -> None:
    """
    Extract refund labels from Excel workbooks and merge into cleaned data.

    If --excel-path is not provided, uses all .xlsx files
    found in the default Excel directory.
    """

    config_path = Path(__file__).with_name("logging.toml")
    if config_path.is_file():
        with config_path.open("rb") as f:
            logging.config.dictConfig(tomllib.load(f))
    else:
        logging.basicConfig(level=logging.INFO)

    # Resolve Excel file paths
    if excel_path is None:
        resolved = _find_all_excel_files()
    else:
        path = Path(excel_path)
        if not path.exists():
            logger.error(f"Excel file not found: {path}")
            raise typer.Exit(code=1)
        resolved = [path]

    if not resolved:
        logger.error("No Excel files found to process")
        raise typer.Exit(code=1)

    if len(resolved) == 1:
        logger.info(f"Processing workbook: {resolved[0].name}")
    else:
        logger.info(f"Processing {len(resolved)} workbooks in {EXCEL_DIR}")

    config = get_default_config()
    if data_path is not None:
        config.data_filename = Path(data_path).name

    extractor = RefundLabelExtractor(config)
    clean_df = extractor.extract(resolved)

    if clean_df is not None:
        merger = LabelMerger(config)
        merger.merge_and_save(clean_df)
        logger.info("Labeling completed successfully")
    else:
        logger.error("Labeling failed — no data extracted")
        raise typer.Exit(code=1)


def _find_all_excel_files() -> list[Path]:
    """Find all .xlsx files in the default Excel directory."""
    EXCEL_DIR.mkdir(parents=True, exist_ok=True)

    xlsx_files = sorted(EXCEL_DIR.glob("*.xlsx"))
    if not xlsx_files:
        logger.error(f"No .xlsx files found in {EXCEL_DIR}")
        raise typer.Exit(code=1)

    return xlsx_files


if __name__ == "__main__":
    main()
