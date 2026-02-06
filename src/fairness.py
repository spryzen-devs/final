"""Features 6-9: Education Need Score, Fairness Calculation, Fairness Score, Left-Out Detection."""

import numpy as np
import pandas as pd

from app.config import ConceptualRole, FAIRNESS_BANDS, NEED_WEIGHTS
from app.models import FairnessReport, RegionResult


def compute_education_need(
    df: pd.DataFrame,
    poverty_col: str,
    dropout_col: str,
    literacy_col: str,
    weights: dict[str, float] | None = None,
    poverty_is_income: bool = False,
) -> pd.Series:
    """
    education_need = 0.4 * poverty + 0.4 * dropout + 0.2 * literacy_deficit
    If poverty_is_income, use 1 - normalized_income (high income = low poverty).
    """
    w = weights or NEED_WEIGHTS
    poverty = pd.to_numeric(df[poverty_col], errors="coerce").fillna(0.5)
    if poverty_is_income:
        p_max = poverty.max()
        poverty = 1 - (poverty / p_max) if p_max and p_max > 0 else 0.5
    dropout = pd.to_numeric(df[dropout_col], errors="coerce").fillna(0.5)
    literacy = pd.to_numeric(df[literacy_col], errors="coerce").fillna(0.5)
    
    # Normalize literacy to 0-1 if needed
    if literacy.max() and literacy.max() > 1:
        literacy = literacy / 100
    literacy_deficit = 1 - literacy
    
    need = w["poverty"] * poverty + w["dropout"] * dropout + w["literacy_deficit"] * literacy_deficit
    return need.clip(0, 1)


def compute_fairness(
    df: pd.DataFrame,
    region_col: str,
    population_col: str,
    aid_col: str,
    education_need: pd.Series,
    data_confidence: float,
) -> FairnessReport:
    """
    Compute aid_per_student, education_fairness, fairness_score (0-100), left-out detection.
    """
    pop = pd.to_numeric(df[population_col], errors="coerce").fillna(1)
    aid = pd.to_numeric(df[aid_col], errors="coerce").fillna(0)
    
    # Per-student aid (avoid division by zero)
    aid_per_student = aid / pop.replace(0, 1)
    
    # Need-adjusted fairness: aid_per_student / education_need
    need_safe = education_need.replace(0, 0.001)
    education_fairness = aid_per_student / need_safe
    
    # Normalize to 0-100
    ef_min = education_fairness.min()
    ef_max = education_fairness.max()
    if ef_max is not None and ef_min is not None and ef_max > ef_min:
        fairness_score = ((education_fairness - ef_min) / (ef_max - ef_min)) * 100
    else:
        fairness_score = pd.Series([50.0] * len(df))
    
    results: list[RegionResult] = []
    for i in range(len(df)):
        row = df.iloc[i]
        region_name = str(row.get(region_col, f"Region_{i}"))
        fs = float(fairness_score.iloc[i])
        need_val = float(education_need.iloc[i])
        
        # Left-out: high need AND low fairness (underserved regions)
        # Removed data_confidence gate - it blocked detection when dataset had low missingness
        is_left_out = need_val > 0.5 and fs < 40
        
        results.append(RegionResult(
            region_id=str(i),
            region_name=region_name,
            population=float(pop.iloc[i]),
            aid=float(aid.iloc[i]),
            aid_per_student=float(aid_per_student.iloc[i]),
            education_need=need_val,
            education_fairness=float(education_fairness.iloc[i]),
            fairness_score=fs,
            data_confidence=data_confidence,
            is_left_out=is_left_out,
        ))
    
    left_out = [r for r in results if r.is_left_out]
    overall = float(np.mean(fairness_score))
    total_budget = float(aid.sum())
    
    return FairnessReport(
        region_results=results,
        total_budget=total_budget,
        overall_fairness=overall,
        left_out_regions=sorted(left_out, key=lambda r: r.education_need, reverse=True),
    )


def get_fairness_band(score: float) -> str:
    """Return diagnostic band: critical | needs_improvement | fairly_supported."""
    if score < 40:
        return "critical"
    if score < 70:
        return "needs_improvement"
    return "fairly_supported"
