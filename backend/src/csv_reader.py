"""Feature 1: Universal CSV Reader - accepts any CSV, handles missing/inconsistent values."""

import re
from io import StringIO

import pandas as pd

from app.models import ColumnMetadata, ParsedDataset


def read_csv(source: str | bytes | StringIO) -> ParsedDataset:
    """
    Read any CSV file, infer types, and extract column metadata.
    
    Args:
        source: File path, file-like object, or raw bytes
        
    Returns:
        ParsedDataset with df, column_metadata, raw_columns
    """
    df = pd.read_csv(source, encoding="utf-8", on_bad_lines="skip")
    
    # Normalize column names: strip whitespace, collapse spaces
    df.columns = [str(c).strip() for c in df.columns]
    raw_columns = list(df.columns)
    
    column_metadata = {}
    for col in df.columns:
        metadata = _infer_column_metadata(df, col)
        column_metadata[col] = metadata
    
    return ParsedDataset(df=df, column_metadata=column_metadata, raw_columns=raw_columns)


def _infer_column_metadata(df: pd.DataFrame, col: str) -> ColumnMetadata:
    """Infer metadata for a single column."""
    series = df[col]
    n = len(series)
    missing = series.isna().sum()
    missing_ratio = missing / n if n > 0 else 0.0
    
    # Tokenize column name (lowercase, alphanumeric tokens)
    tokens = re.findall(r"[a-z0-9]+", str(col).lower())
    
    # Try numeric
    numeric_series = pd.to_numeric(series, errors="coerce")
    numeric_count = numeric_series.notna().sum()
    
    if numeric_count >= n * 0.5:
        # Treat as numeric
        valid = numeric_series.dropna()
        return ColumnMetadata(
            column=col,
            dtype="numeric",
            mean=float(valid.mean()) if len(valid) > 0 else None,
            median=float(valid.median()) if len(valid) > 0 else None,
            min_val=float(valid.min()) if len(valid) > 0 else None,
            max_val=float(valid.max()) if len(valid) > 0 else None,
            missing_ratio=missing_ratio,
            tokens=tokens,
        )
    else:
        return ColumnMetadata(
            column=col,
            dtype="categorical",
            mean=None,
            median=None,
            min_val=None,
            max_val=None,
            missing_ratio=missing_ratio,
            tokens=tokens,
        )
