"""Tests for data cleaning missing value rules."""

import pandas as pd
import pytest

from app.ml.data.cleaning import CleaningConfig, DataCleaning, StrategyType


def test_cleaning_fills_refund_targets(tmp_path) -> None:
    """Ensure refund targets are filled using status-aware rules."""
    df = pd.DataFrame(
        {
            "status_of_refund": [
                "Ongoing w/ refund",
                "Complete",
                None,
                "Complete",
            ],
            "rate_of_refund": [None, None, 80, 90],
        }
    )
    csv_path = tmp_path / "refunds.csv"
    df.to_csv(csv_path, index=False)

    config = CleaningConfig()
    config.add_column_strategy(config.status_of_refund_column, StrategyType.MODE)
    config.add_column_strategy(config.rate_of_refund_column, StrategyType.MEDIAN)

    cleaner = DataCleaning(csv_path, config)
    result = cleaner.clean()

    assert result is not None
    assert result["status_of_refund"].isna().sum() == 0
    assert result.loc[0, "rate_of_refund"] == 100
    assert result.loc[1, "rate_of_refund"] == pytest.approx(90)
    assert result.loc[2, "status_of_refund"] == "Complete"
