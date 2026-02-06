"""Improved fairness calculation with simple, beginner-friendly logic."""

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
    Compute education need score (0-1) based on poverty, dropout, and literacy.
    
    Higher score = greater need for support.
    """
    w = weights or NEED_WEIGHTS
    poverty = pd.to_numeric(df[poverty_col], errors="coerce").fillna(0.5)
    
    if poverty_is_income:
        # Convert income to poverty (higher income = lower poverty)
        p_max = poverty.max()
        if p_max and p_max > 0:
            poverty = 1 - (poverty / p_max)
        else:
            poverty = pd.Series([0.5] * len(df))
    
    dropout = pd.to_numeric(df[dropout_col], errors="coerce").fillna(0.5)
    literacy = pd.to_numeric(df[literacy_col], errors="coerce").fillna(0.5)
    
    # Normalize literacy to 0-1 if given as percentage
    if literacy.max() and literacy.max() > 1:
        literacy = literacy / 100
    
    literacy_deficit = 1 - literacy
    
    # Weighted combination
    need = (
        w["poverty"] * poverty +
        w["dropout"] * dropout +
        w["literacy_deficit"] * literacy_deficit
    )
    
    return need.clip(0, 1)


def compute_simple_fairness_score(aid_actual: float, aid_expected: float) -> float:
    """
    Simple fairness score (0-100) that's easy to understand.
    
    100 = Perfect fairness (getting exactly what's needed)
    <70 = Needs improvement (getting too much or too little)
    <40 = Critical (severe mismatch)
    
    Args:
        aid_actual: Actual aid received
        aid_expected: Aid that should be received based on need
        
    Returns:
        Score from 0-100
    """
    if aid_expected <= 0:
        return 50.0  # Neutral if no need
    
    ratio = aid_actual / aid_expected
    
    # Perfect fairness when ratio = 1.0
    # Penalty grows as we move away from 1.0
    if ratio >= 2.0:
        # Severely over-aided
        score = 20.0
    elif ratio >= 1.5:
        # Over-aided
        score = 40.0 + (2.0 - ratio) * 60
    elif ratio >= 1.0:
        # Slightly over-aided (still pretty fair)
        score = 80.0 + (1.5 - ratio) * 40
    elif ratio >= 0.7:
        # Slightly under-aided
        score = 50.0 + (ratio - 0.7) * 100
    elif ratio >= 0.5:
        # Under-aided
        score = 30.0 + (ratio - 0.5) * 100
    else:
        # Severely under-aided
        score = ratio * 60
    
    return max(0.0, min(100.0, score))


def compute_fairness(
    df: pd.DataFrame,
    region_col: str,
    population_col: str,
    aid_col: str,
    education_need: pd.Series,
    data_confidence: float,
) -> FairnessReport:
    """
    Compute comprehensive fairness metrics for all regions.
    
    Uses simple, transparent logic suitable for NGO/educational use.
    """
    pop = pd.to_numeric(df[population_col], errors="coerce").fillna(1)
    aid = pd.to_numeric(df[aid_col], errors="coerce").fillna(0)
    
    # Avoid division by zero
    pop_safe = pop.replace(0, 1)
    
    # Aid per student (person)
    aid_per_student = aid / pop_safe
    
    # Calculate total budget and total need
    total_budget = float(aid.sum())
    total_need = education_need.sum()
    
    results: list[RegionResult] = []
    fairness_scores = []
    
    for i in range(len(df)):
        row = df.iloc[i]
        region_name = str(row.get(region_col, f"Region_{i}"))
        
        need_val = float(education_need.iloc[i])
        pop_val = float(pop.iloc[i])
        aid_val = float(aid.iloc[i])
        aid_per_stu = float(aid_per_student.iloc[i])
        
        # Calculate expected (ideal) aid based on proportional need
        if total_need > 0:
            ideal_aid = (need_val / total_need) * total_budget
        else:
            ideal_aid = total_budget / len(df)
        
        # Compute simple fairness score
        fs = compute_simple_fairness_score(aid_val, ideal_aid)
        fairness_scores.append(fs)
        
        # Education fairness (raw ratio for analysis)
        need_safe = max(need_val, 0.001)
        education_fairness = aid_per_stu / need_safe
        
        # Determine if region is "left out" (high need, low fairness, data uncertainty)
        is_left_out = (
            need_val > 0.6 and
            fs < 40 and
            data_confidence < 0.85
        )
        
        results.append(RegionResult(
            region_id=str(i),
            region_name=region_name,
            population=pop_val,
            aid=aid_val,
            aid_per_student=aid_per_stu,
            education_need=need_val,
            education_fairness=education_fairness,
            fairness_score=fs,
            data_confidence=data_confidence,
            is_left_out=is_left_out,
            ideal_aid=ideal_aid,
            aid_gap=ideal_aid - aid_val,
        ))
    
    # Calculate overall fairness
    overall = float(np.mean(fairness_scores)) if fairness_scores else 50.0
    
    # Identify left-out regions
    left_out = [r for r in results if r.is_left_out]
    left_out_sorted = sorted(left_out, key=lambda r: r.education_need, reverse=True)
    
    return FairnessReport(
        region_results=results,
        total_budget=total_budget,
        overall_fairness=overall,
        left_out_regions=left_out_sorted,
    )


def get_fairness_band(score: float) -> str:
    """
    Return simple fairness category.
    
    Returns:
        "critical" | "needs_improvement" | "fairly_supported"
    """
    if score < 40:
        return "critical"
    if score < 70:
        return "needs_improvement"
    return "fairly_supported"


def get_fairness_emoji(score: float) -> str:
    """Get emoji representing fairness level (for child-friendly UI)."""
    if score >= 70:
        return "✅"
    elif score >= 40:
        return "⚠️"
    else:
        return "❌"


def get_fairness_simple_text(score: float) -> str:
    """Get simple text description suitable for children."""
    if score >= 90:
        return "Very Fair"
    elif score >= 70:
        return "Pretty Fair"
    elif score >= 50:
        return "Needs Help"
    elif score >= 30:
        return "Not Fair"
    else:
        return "Very Unfair"
