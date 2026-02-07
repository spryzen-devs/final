"""Data models for the Education Fair Aid system."""

from dataclasses import dataclass, field
from typing import Any, Optional

import pandas as pd


@dataclass
class ColumnMetadata:
    """Metadata for a single column."""
    column: str
    dtype: str  # 'numeric' | 'categorical'
    mean: Optional[float] = None
    median: Optional[float] = None
    min_val: Optional[float] = None
    max_val: Optional[float] = None
    missing_ratio: float = 0.0
    tokens: list[str] = field(default_factory=list)


@dataclass
class ParsedDataset:
    """Output of the Universal CSV Reader."""
    df: pd.DataFrame
    column_metadata: dict[str, ColumnMetadata]
    raw_columns: list[str]


@dataclass
class MergeResult:
    """Result of merging multiple CSV files."""
    merged_df: pd.DataFrame
    join_keys: list[str]
    source_file_count: int
    original_row_counts: list[int]
    merged_row_count: int
    warnings: list[str] = field(default_factory=list)
    quality_score: float = 100.0



@dataclass
class SemanticMapping:
    """Maps column name to conceptual role with confidence."""
    column: str
    role: str
    confidence: float  # 0-1
    is_derived: bool = False


@dataclass
class RegionResult:
    """Fairness and need metrics for a single region."""
    region_id: str
    region_name: str
    population: float
    aid: float
    aid_per_student: float
    education_need: float
    education_fairness: float
    fairness_score: float  # 0-100
    data_confidence: float
    is_left_out: bool
    ideal_aid: Optional[float] = None
    aid_gap: Optional[float] = None


@dataclass
class FairnessReport:
    """Full fairness analysis output."""
    region_results: list[RegionResult]
    total_budget: float
    overall_fairness: float
    left_out_regions: list[RegionResult]
    before_after: Optional[dict] = None
