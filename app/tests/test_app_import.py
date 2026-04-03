"""Regression tests for application startup imports."""

from pathlib import Path
import subprocess
import sys


def test_app_main_imports_without_spacy_runtime_dependencies():
    """The API should import when spaCy is disabled in settings."""
    project_root = Path(__file__).resolve().parents[2]

    result = subprocess.run(
        [sys.executable, "-c", "from app.main import app; print(app.title)"],
        cwd=project_root,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
