from pathlib import Path
from app.core.config import settings

EXCEL_DIR: Path = settings.data_root_dir / "raw" / "excel"
OUTPUT_CSV_DIR: Path = settings.csv_dir
