import logging

import pandas as pd

logger = logging.getLogger(__name__)

EXPECTED_COLUMNS = ["timestamp", "temperature", "humidity", "wind_speed"]

VALUE_RANGES = {
    "temperature": (-60, 60),
    "humidity": (0, 100),
    "wind_speed": (0, 200),
}


class ValidationError(Exception):
    """Raised when the extracted data fails a validation check."""


def validate_weather(df: pd.DataFrame, min_rows: int = 1) -> pd.DataFrame:
    """Run data quality checks and return the validated DataFrame."""
    # 1. Columns
    missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        raise ValidationError(f"Missing columns: {missing}")

    # 2. Row count
    if len(df) < min_rows:
        raise ValidationError(f"Expected at least {min_rows} rows, got {len(df)}")

    # 3. Nulls
    null_counts = df[EXPECTED_COLUMNS].isnull().sum()
    if null_counts.any():
        raise ValidationError(f"Null values found: {null_counts[null_counts > 0].to_dict()}")

    # 4. Duplicate timestamps
    duplicates = df["timestamp"].duplicated().sum()
    if duplicates:
        raise ValidationError(f"{duplicates} duplicate timestamps found")

    # 5. Value ranges
    for column, (low, high) in VALUE_RANGES.items():
        out_of_range = ((df[column] < low) | (df[column] > high)).sum()
        if out_of_range:
            raise ValidationError(
                f"{out_of_range} values in '{column}' outside range [{low}, {high}]"
            )

    logger.info("Validation passed for %d rows", len(df))
    return df