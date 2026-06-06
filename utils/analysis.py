"""Dataset analysis and summary utilities."""

from __future__ import annotations

from typing import Any

import pandas as pd

NUMERIC_MISSING_PLACEHOLDERS = {
    "-",
    "—",
    "–",
    "",
    "na",
    "n/a",
    "null",
    "none",
    "nan",
    ".",
}
NUMERIC_CONVERSION_THRESHOLD = 0.8


def get_dataset_overview(df: pd.DataFrame) -> dict[str, Any]:
    """Return high-level dataset metrics."""
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "memory_usage_mb": float(round(df.memory_usage(deep=True).sum() / (1024 ** 2), 2)),
    }


def get_dtype_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return column names with their pandas dtypes."""
    return (
        pd.DataFrame({"Column": df.columns, "Data Type": df.dtypes.astype(str).values})
        .reset_index(drop=True)
    )


def get_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Return missing value counts and percentages per column."""
    missing_count = df.isna().sum()
    missing_pct = (missing_count / len(df) * 100).round(2) if len(df) else 0

    summary = pd.DataFrame(
        {
            "Column": df.columns,
            "Missing Count": missing_count.values,
            "Missing %": missing_pct.values if hasattr(missing_pct, "values") else missing_pct,
        }
    )

    return summary.sort_values("Missing Count", ascending=False).reset_index(drop=True)


def get_data_quality_score(df: pd.DataFrame) -> float:
    """Calculate a simple data quality score from missing values and duplicates."""
    if df.empty:
        return 100.0

    total_values = df.shape[0] * df.shape[1]
    missing_total = df.isna().sum().sum()
    duplicate_pct = df.duplicated().mean() if df.shape[0] else 0
    missing_pct = missing_total / total_values if total_values else 0

    score = 100.0 - (missing_pct * 50.0) - (duplicate_pct * 30.0)
    return float(max(0.0, min(100.0, round(score, 1))))


def _normalize_missing_placeholders(series: pd.Series) -> pd.Series:
    """Replace common non-numeric placeholders with NA before conversion."""
    normalized = series.copy()

    if pd.api.types.is_numeric_dtype(normalized):
        return normalized

    as_string = normalized.astype("string")
    stripped = as_string.str.strip()
    lower = stripped.str.lower()
    placeholder_mask = lower.isin(NUMERIC_MISSING_PLACEHOLDERS)
    return stripped.mask(placeholder_mask, pd.NA)


def _is_convertible_text_column(series: pd.Series) -> bool:
    """Return True when a text column is mostly numeric after cleaning."""
    cleaned = _normalize_missing_placeholders(series)
    numeric = pd.to_numeric(cleaned, errors="coerce")

    non_null_count = cleaned.notna().sum()
    if non_null_count == 0:
        return False

    valid_ratio = numeric.notna().sum() / non_null_count
    return valid_ratio >= NUMERIC_CONVERSION_THRESHOLD


def convert_numeric_like_columns(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """
    Detect text columns that look numeric and convert them.

    Placeholder values such as '-' are converted to NaN.
    """
    converted_df = df.copy()
    converted_columns: list[str] = []

    for column in converted_df.columns:
        series = converted_df[column]

        if pd.api.types.is_numeric_dtype(series):
            continue
        if pd.api.types.is_bool_dtype(series):
            continue
        if pd.api.types.is_datetime64_any_dtype(series):
            continue
        if not (
            pd.api.types.is_object_dtype(series)
            or pd.api.types.is_string_dtype(series)
            or pd.api.types.is_categorical_dtype(series)
        ):
            continue

        try:
            if not _is_convertible_text_column(series):
                continue

            cleaned = _normalize_missing_placeholders(series)
            converted_df[column] = pd.to_numeric(cleaned, errors="coerce")
            converted_columns.append(str(column))
        except Exception:
            continue

    return converted_df, converted_columns


def prepare_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Prepare a dataset for analysis by inferring numeric columns from text."""
    try:
        return convert_numeric_like_columns(df)
    except Exception:
        return df.copy(), []


def get_descriptive_statistics(df: pd.DataFrame) -> dict[str, Any]:
    """
    Return descriptive statistics for numeric columns.

    Returns a result dictionary with stats, an optional message, and converted columns.
    """
    try:
        prepared_df, converted_columns = prepare_dataframe(df)
        numeric_columns = get_numeric_columns(prepared_df)

        if not numeric_columns:
            return {
                "stats": None,
                "message": "No numeric columns found for statistical analysis.",
                "converted_columns": converted_columns,
            }

        numeric_stats = prepared_df[numeric_columns].describe().T
        numeric_stats.index.name = "Column"
        numeric_stats = numeric_stats.reset_index()

        return {
            "stats": numeric_stats,
            "message": None,
            "converted_columns": converted_columns,
        }
    except Exception:
        return {
            "stats": None,
            "message": "No numeric columns found for statistical analysis.",
            "converted_columns": [],
        }


def get_numeric_columns(df: pd.DataFrame) -> list[str]:
    """Return list of numeric column names."""
    return df.select_dtypes(include="number").columns.tolist()


def get_categorical_columns(df: pd.DataFrame) -> list[str]:
    """Return list of categorical/object column names."""
    return df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()


def get_datetime_columns(df: pd.DataFrame) -> list[str]:
    """Return list of datetime column names."""
    return df.select_dtypes(include=["datetime", "datetimetz"]).columns.tolist()
