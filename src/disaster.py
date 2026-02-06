"""Feature 12: Disaster-Aware Education Aid Adjustment."""

import pandas as pd


def apply_disaster_adjustment(
    education_need: pd.Series,
    disaster_col: str | None,
    df: pd.DataFrame,
) -> pd.Series:
    """
    adjusted_need = education_need * (1 + disaster_severity)
    Reprioritizes crisis-hit and high dropout-risk regions.
    """
    if not disaster_col or disaster_col not in df.columns:
        return education_need
    
    disaster = pd.to_numeric(df[disaster_col], errors="coerce").fillna(0)
    # Normalize disaster to 0-1 if needed
    if disaster.max() and disaster.max() > 1:
        disaster = disaster / disaster.max()
    
    return education_need * (1 + disaster)
