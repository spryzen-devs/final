"""Multi-file CSV merger with automatic column detection."""

import pandas as pd
from typing import List, Tuple, Dict, Any
import re


def detect_common_columns(dataframes: List[pd.DataFrame]) -> List[str]:
    """
    Auto-detect common columns across multiple DataFrames.
    
    Prioritizes columns commonly used as join keys:
    - State, Region, District, Location (and variations)
    - Year, Date, Time, Period (and variations)
    
    Args:
        dataframes: List of pandas DataFrames to analyze
        
    Returns:
        List of common column names found in all DataFrames
    """
    if not dataframes:
        return []
    
    if len(dataframes) == 1:
        # Single file - return likely key columns if they exist
        df = dataframes[0]
        priority_patterns = [
            r'state', r'region', r'district', r'location', r'area', r'zone',
            r'year', r'date', r'time', r'period', r'month', r'quarter'
        ]
        likely_keys = []
        for col in df.columns:
            col_lower = str(col).lower()
            for pattern in priority_patterns:
                if re.search(pattern, col_lower):
                    likely_keys.append(col)
                    break
        return likely_keys
    
    # Find columns that exist in ALL DataFrames
    # Normalize column names for comparison (case-insensitive, strip whitespace)
    normalized_columns = []
    original_columns_map = {}
    
    for df in dataframes:
        normalized = {}
        for col in df.columns:
            norm_col = str(col).strip().lower()
            normalized[norm_col] = col
        normalized_columns.append(set(normalized.keys()))
        original_columns_map.update(normalized)
    
    # Find intersection of all column sets
    common_normalized = set.intersection(*normalized_columns)
    
    if not common_normalized:
        return []
    
    # Convert back to original column names (use first occurrence)
    common_original = [original_columns_map[nc] for nc in common_normalized]
    
    # Prioritize certain column types as join keys
    priority_patterns = [
        r'state', r'region', r'district', r'location', r'area', r'zone',
        r'year', r'date', r'time', r'period', r'month', r'quarter'
    ]
    
    priority_cols = []
    other_cols = []
    
    for col in common_original:
        col_lower = str(col).lower()
        is_priority = False
        for pattern in priority_patterns:
            if re.search(pattern, col_lower):
                priority_cols.append(col)
                is_priority = True
                break
        if not is_priority:
            other_cols.append(col)
    
    # Return priority columns first, then others
    return priority_cols + other_cols


def merge_csv_files(
    dataframes: List[pd.DataFrame],
    join_keys: List[str] = None,
    how: str = 'outer'
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Merge multiple DataFrames using specified or auto-detected join keys.
    
    Args:
        dataframes: List of pandas DataFrames to merge
        join_keys: Optional list of column names to use as join keys.
                  If None, will auto-detect common columns.
        how: Join type ('outer', 'inner', 'left', 'right'). Default 'outer'
             to preserve all data from all files.
    
    Returns:
        Tuple of (merged_dataframe, metadata_dict)
        metadata includes: join_keys, source_counts, merge_warnings, etc.
    """
    if not dataframes:
        raise ValueError("No DataFrames provided for merging")
    
    if len(dataframes) == 1:
        # Single file - return as-is with metadata
        metadata = {
            'source_file_count': 1,
            'join_keys': [],
            'original_row_counts': [len(dataframes[0])],
            'merged_row_count': len(dataframes[0]),
            'warnings': [],
            'merge_method': 'single_file'
        }
        return dataframes[0].copy(), metadata
    
    # Auto-detect join keys if not provided
    if join_keys is None:
        join_keys = detect_common_columns(dataframes)
    
    if not join_keys:
        # No common columns - perform cross join or raise error
        metadata = {
            'source_file_count': len(dataframes),
            'join_keys': [],
            'original_row_counts': [len(df) for df in dataframes],
            'merged_row_count': 0,
            'warnings': ['No common columns detected. Cannot merge files automatically.'],
            'merge_method': 'failed'
        }
        raise ValueError(
            "No common columns found across all files. "
            "Please ensure files have at least one matching column (e.g., State, Year, Region)."
        )
    
    # Track original row counts
    original_row_counts = [len(df) for df in dataframes]
    
    # Perform sequential merges
    merged = dataframes[0].copy()
    warnings = []
    
    for i, df in enumerate(dataframes[1:], start=1):
        # Check if join keys exist in current df
        missing_keys = [k for k in join_keys if k not in df.columns]
        if missing_keys:
            warnings.append(
                f"File {i+1} is missing join keys: {missing_keys}. "
                f"Skipping this file or using available keys."
            )
            # Use only available keys
            available_keys = [k for k in join_keys if k in df.columns and k in merged.columns]
            if not available_keys:
                warnings.append(f"File {i+1} has no common keys with previous data. Skipping.")
                continue
            current_keys = available_keys
        else:
            current_keys = join_keys
        
        # Merge
        try:
            merged = pd.merge(
                merged,
                df,
                on=current_keys,
                how=how,
                suffixes=('', f'_file{i+1}')
            )
        except Exception as e:
            warnings.append(f"Error merging file {i+1}: {str(e)}")
            continue
    
    # Check merge quality
    merged_row_count = len(merged)
    if how == 'outer' and merged_row_count < max(original_row_counts):
        warnings.append(
            f"Merged data has {merged_row_count} rows, less than largest input ({max(original_row_counts)} rows). "
            "Some data may have been lost due to key mismatches."
        )
    
    metadata = {
        'source_file_count': len(dataframes),
        'join_keys': join_keys,
        'original_row_counts': original_row_counts,
        'merged_row_count': merged_row_count,
        'warnings': warnings,
        'merge_method': how,
        'total_columns': len(merged.columns)
    }
    
    return merged, metadata


def validate_merge_quality(
    merged_df: pd.DataFrame,
    metadata: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Validate the quality of the merged DataFrame.
    
    Args:
        merged_df: The merged DataFrame
        metadata: Metadata from merge_csv_files
        
    Returns:
        Dictionary with validation results and quality metrics
    """
    validation = {
        'is_valid': True,
        'quality_score': 100.0,  # 0-100
        'issues': []
    }
    
    # Check for excessive missing data
    missing_ratio = merged_df.isna().sum().sum() / (len(merged_df) * len(merged_df.columns))
    if missing_ratio > 0.5:
        validation['issues'].append(
            f"High missing data ratio: {missing_ratio:.1%}. "
            "Merged data may have many incomplete rows."
        )
        validation['quality_score'] -= 30
    
    # Check if merge resulted in very few rows
    max_input_rows = max(metadata['original_row_counts'])
    if metadata['merged_row_count'] < max_input_rows * 0.5:
        validation['issues'].append(
            f"Merged data has only {metadata['merged_row_count']} rows, "
            f"which is less than 50% of the largest input ({max_input_rows} rows)."
        )
        validation['quality_score'] -= 20
        validation['is_valid'] = False
    
    # Check for duplicate columns (from merge conflicts)
    duplicate_pattern = re.compile(r'.*_file\d+$')
    duplicate_cols = [col for col in merged_df.columns if duplicate_pattern.match(col)]
    if duplicate_cols:
        validation['issues'].append(
            f"Found {len(duplicate_cols)} duplicate columns from merge: {duplicate_cols[:5]}..."
        )
        validation['quality_score'] -= 10
    
    # Add warnings from merge process
    if metadata.get('warnings'):
        validation['issues'].extend(metadata['warnings'])
        validation['quality_score'] -= len(metadata['warnings']) * 5
    
    validation['quality_score'] = max(0, validation['quality_score'])
    
    return validation
