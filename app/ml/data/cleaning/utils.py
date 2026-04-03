from pathlib import Path
from app.core.config import settings

CSV_DIR = settings.csv_dir
RAWDATACSV: Path = CSV_DIR / "labeled.csv"
