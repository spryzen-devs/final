"""Feature 4: Derived Indicator Engine + Feature 5: Normalization & Robustness."""

import numpy as np
import pandas as pd
from sklearn.impute import KNNImputer

from app.config import ConceptualRole


def derive_missing_indicators(
    df: pd.DataFrame,
    role_to_col: dict[str, str],
) -> tuple[pd.DataFrame, dict[str, tuple[float, bool]]]:
    """
    Derive missing conceptual columns from available data.
    Returns (augmented_df, derived_confidence_map).
    """
    result = df.copy()
    derived_conf: dict[str, tuple[float, bool]] = {}  # col_or_role -> (confidence, is_derived)
    
    # dropout ≈ 1 - literacy
    if ConceptualRole.DROPOUT.value not in role_to_col and ConceptualRole.LITERACY.value in role_to_col:
        lit_col = role_to_col[ConceptualRole.LITERACY.value]
        lit = pd.to_numeric(result[lit_col], errors="coerce")
        # If literacy is 0-1 or 0-100, normalize to 0-1
        if lit.max() and lit.max() > 1:
            lit = lit / 100
        result["_derived_dropout"] = 1 - lit
        derived_conf["_derived_dropout"] = (0.7, True)
    
    # poverty ≈ inverse of income (if income-like column exists)
    if ConceptualRole.POVERTY.value not in role_to_col:
        income_col = role_to_col.get(ConceptualRole.POVERTY.value) or next(
            (c for c in result.columns if "income" in str(c).lower()), None
        )
        if income_col and income_col in result.columns:
            inc = pd.to_numeric(result[income_col], errors="coerce")
            # Inverse: high income -> low poverty
            if inc.max() and inc.max() > 0:
                result["_derived_poverty"] = 1 - (inc / inc.max())
            else:
                result["_derived_poverty"] = 0.5  # unknown
            derived_conf["_derived_poverty"] = (0.6, True)
        else:
            result["_derived_poverty"] = 0.5
            derived_conf["_derived_poverty"] = (0.3, True)
    
    # disaster_severity = 0 if missing
    if ConceptualRole.DISASTER.value not in role_to_col:
        result["_derived_disaster"] = 0.0
        derived_conf["_derived_disaster"] = (0.0, True)
    
    return result, derived_conf


def normalize_dataset(
    df: pd.DataFrame,
    numeric_cols: list[str],
) -> tuple[pd.DataFrame, float]:
    """
    Normalize numeric columns: 0-1 scaling, log-scale for large values.
    Returns (normalized_df, data_confidence_score).
    """
    result = df.copy()
    confidences = []
    
    for col in numeric_cols:
        if col not in result.columns:
            continue
        s = pd.to_numeric(result[col], errors="coerce")
        valid = s.dropna()
        if len(valid) == 0:
            continue
        missing_ratio = s.isna().sum() / len(s)
        conf = 1 - missing_ratio
        
        # Log-scale if values are very large (e.g. monetary)
        if valid.max() and valid.max() > 1e6:
            s_norm = np.log1p(s.fillna(valid.median()))
        else:
            s_norm = s
        
        # Min-max to 0-1
        vmin = s_norm.min()
        vmax = s_norm.max()
        if vmax is not None and vmin is not None and vmax > vmin:
            result[f"_norm_{col}"] = (s_norm - vmin) / (vmax - vmin)
        else:
            result[f"_norm_{col}"] = 0.5
        confidences.append(conf)
    
    data_confidence = np.mean(confidences) if confidences else 0.5
    return result, float(data_confidence)


def impute_missing(df: pd.DataFrame, numeric_cols: list[str], k: int = 3) -> pd.DataFrame:
    """Median/KNN imputation for numeric columns."""
    result = df.copy()
    cols = [c for c in numeric_cols if c in result.columns]
    if not cols:
        return result
    subset = result[cols].select_dtypes(include=[np.number])
    if subset.isna().sum().sum() == 0:
        return result
    imputer = KNNImputer(n_neighbors=min(k, len(result), len(cols)))
    result[subset.columns] = imputer.fit_transform(subset)
    return result
