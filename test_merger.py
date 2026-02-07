"""Test script to verify CSV merger functionality."""

import pandas as pd
import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from src.csv_merger import detect_common_columns, merge_csv_files, validate_merge_quality

# Create test dataframes
df1 = pd.DataFrame({
    'State': ['California', 'Texas', 'New York', 'Florida', 'Illinois'],
    'Year': [2023, 2023, 2023, 2023, 2023],
    'Population': [12000, 15000, 8000, 22000, 9500],
    'Income_Index': [0.72, 0.45, 0.88, 0.32, 0.61]
})

df2 = pd.DataFrame({
    'State': ['California', 'Texas', 'New York', 'Florida', 'Illinois'],
    'Year': [2023, 2023, 2023, 2023, 2023],
    'Aid_Allocated': [450000, 280000, 520000, 120000, 380000],
    'Literacy_Rate': [78, 52, 85, 41, 65]
})

df3 = pd.DataFrame({
    'State': ['California', 'Texas', 'New York', 'Florida', 'Illinois'],
    'Year': [2023, 2023, 2023, 2023, 2023],
    'Dropout_Rate': [5.2, 12.3, 3.8, 18.5, 8.1],
    'Disaster_Severity': [0.1, 0.3, 0.0, 0.8, 0.2]
})

print("=" * 60)
print("Testing CSV Merger Module")
print("=" * 60)

# Test 1: Detect common columns
print("\n[Test 1] Detecting common columns...")
common_cols = detect_common_columns([df1, df2, df3])
print(f"Common columns found: {common_cols}")
assert 'State' in common_cols or 'Year' in common_cols, "Should find State or Year as common columns"
print("✓ Test 1 passed")

# Test 2: Merge multiple files
print("\n[Test 2] Merging multiple files...")
merged_df, metadata = merge_csv_files([df1, df2, df3])
print(f"Merged DataFrame shape: {merged_df.shape}")
print(f"Join keys used: {metadata['join_keys']}")
print(f"Source files: {metadata['source_file_count']}")
print(f"Original row counts: {metadata['original_row_counts']}")
print(f"Merged row count: {metadata['merged_row_count']}")
print(f"Warnings: {metadata['warnings']}")

assert merged_df.shape[0] == 5, "Should have 5 rows after merge"
assert 'Population' in merged_df.columns, "Should have Population column"
assert 'Aid_Allocated' in merged_df.columns, "Should have Aid_Allocated column"
assert 'Dropout_Rate' in merged_df.columns, "Should have Dropout_Rate column"
print("✓ Test 2 passed")

# Test 3: Validate merge quality
print("\n[Test 3] Validating merge quality...")
validation = validate_merge_quality(merged_df, metadata)
print(f"Merge is valid: {validation['is_valid']}")
print(f"Quality score: {validation['quality_score']}")
print(f"Issues: {validation['issues']}")
assert validation['is_valid'], "Merge should be valid"
assert validation['quality_score'] >= 80, "Quality score should be high"
print("✓ Test 3 passed")

# Test 4: Single file (no merge needed)
print("\n[Test 4] Testing single file handling...")
single_merged, single_meta = merge_csv_files([df1])
print(f"Single file shape: {single_merged.shape}")
print(f"Metadata: {single_meta}")
assert single_merged.shape == df1.shape, "Single file should remain unchanged"
assert single_meta['source_file_count'] == 1, "Should show 1 source file"
print("✓ Test 4 passed")

# Test 5: Show merged data preview
print("\n[Test 5] Merged data preview:")
print(merged_df.head())

print("\n" + "=" * 60)
print("All tests passed successfully! ✓")
print("=" * 60)
