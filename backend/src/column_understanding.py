"""Feature 2: Column Understanding Layer - extracts structural meaning from columns."""

from app.models import ColumnMetadata, ParsedDataset


def enrich_column_understanding(parsed: ParsedDataset) -> ParsedDataset:
    """
    Enriches parsed dataset with distribution shape and additional stats.
    The parsed dataset already has basic metadata; this adds distribution info.
    """
    # Column understanding is largely done in csv_reader (type, range, missing, tokens).
    # This module can add distribution shape (skew, etc.) if needed.
    return parsed


def get_column_summary(metadata: ColumnMetadata) -> dict:
    """Return a dict suitable for UI display."""
    return {
        "column": metadata.column,
        "type": metadata.dtype,
        "mean": metadata.mean,
        "median": metadata.median,
        "min": metadata.min_val,
        "max": metadata.max_val,
        "missing_ratio": round(metadata.missing_ratio, 3),
        "tokens": metadata.tokens,
    }
