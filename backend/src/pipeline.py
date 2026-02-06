"""Orchestrates the full Education Fair Aid pipeline."""

import pandas as pd

from app.config import ConceptualRole
from app.models import FairnessReport, ParsedDataset
from src.allocation import compute_ideal_allocation, conservative_reallocation
from src.csv_reader import read_csv
from src.disaster import apply_disaster_adjustment
from src.fairness import compute_education_need, compute_fairness
from src.indicators import derive_missing_indicators, impute_missing, normalize_dataset
from src.semantic_mapping import get_role_to_column, map_columns_to_roles


def run_pipeline(
    csv_source,
    role_overrides: dict[str, str] | None = None,
    disaster_mode: bool = False,
) -> tuple[ParsedDataset, FairnessReport, dict]:
    """
    Full pipeline: CSV -> Parse -> Map -> Derive -> Normalize -> Need -> Fairness -> Allocation.
    
    role_overrides: { "REGION": "district_name", "AID": "total_funds_2023", ... }
    disaster_mode: apply disaster-aware adjustment to education need.
    
    Returns (parsed, report, role_to_col_used).
    """
    parsed = read_csv(csv_source)
    
    mappings = map_columns_to_roles(parsed)
    role_to_col = get_role_to_column(mappings)
    
    # Apply user overrides
    if role_overrides:
        for role, col in role_overrides.items():
            if col and col in parsed.df.columns:
                role_to_col[role] = col
    
    df = parsed.df.copy()
    
    # Derive missing indicators
    df, _ = derive_missing_indicators(df, role_to_col)
    
    # Resolve column names for each role (use derived if needed)
    region_col = role_to_col.get(ConceptualRole.REGION.value)
    pop_col = role_to_col.get(ConceptualRole.POPULATION.value)
    aid_col = role_to_col.get(ConceptualRole.AID.value)
    poverty_col = role_to_col.get(ConceptualRole.POVERTY.value) or "_derived_poverty"
    dropout_col = role_to_col.get(ConceptualRole.DROPOUT.value) or "_derived_dropout"
    literacy_col = role_to_col.get(ConceptualRole.LITERACY.value)
    disaster_col = role_to_col.get(ConceptualRole.DISASTER.value) or ("_derived_disaster" if "_derived_disaster" in df.columns else None)
    
    # Ensure we have required columns; create fallbacks
    if not region_col:
        region_col = df.columns[0]
    if not pop_col:
        df["_derived_population"] = 1000
        pop_col = "_derived_population"
    if not aid_col:
        df["_derived_aid"] = 0
        aid_col = "_derived_aid"
    if not literacy_col:
        df["_derived_literacy"] = 0.5
        literacy_col = "_derived_literacy"
    if dropout_col not in df.columns:
        df["_derived_dropout"] = 0.5
        dropout_col = "_derived_dropout"
    if poverty_col not in df.columns:
        df["_derived_poverty"] = 0.5
        poverty_col = "_derived_poverty"
    
    # Impute
    numeric_cols = [c for c in [pop_col, aid_col, poverty_col, dropout_col, literacy_col] if c in df.columns]
    df = impute_missing(df, numeric_cols)
    
    # Normalize & confidence
    df, data_confidence = normalize_dataset(df, numeric_cols)
    
    # Education need (invert income if poverty_col is income-like)
    poverty_is_income = "income" in str(poverty_col).lower()
    education_need = compute_education_need(
        df, poverty_col, dropout_col, literacy_col, poverty_is_income=poverty_is_income
    )
    
    if disaster_mode and disaster_col:
        education_need = apply_disaster_adjustment(education_need, disaster_col, df)
    
    # Fairness
    report = compute_fairness(
        df, region_col, pop_col, aid_col, education_need, data_confidence
    )
    
    # Ideal allocation & gaps
    report = compute_ideal_allocation(report)
    
    role_used = {
        "REGION": region_col,
        "POPULATION": pop_col,
        "AID": aid_col,
        "POVERTY": poverty_col,
        "DROPOUT": dropout_col,
        "LITERACY": literacy_col,
        "DISASTER": disaster_col,
    }
    
    return parsed, report, role_used
