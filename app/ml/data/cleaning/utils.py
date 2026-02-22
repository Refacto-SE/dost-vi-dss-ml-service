from pathlib import Path
from app.ml.config import ml_settings

CSV_DIR = ml_settings.csv_dir
RAWDATACSV: Path = CSV_DIR / "data.csv"
