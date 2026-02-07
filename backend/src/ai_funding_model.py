"""
AI-powered aid prediction system with automatic column detection.

This module predicts ideal funding for ANY type of aid dataset using
an ML model. It automatically detects beneficiary and funding columns
using fuzzy keyword matching.
"""

import pandas as pd
import numpy as np
import pickle
from pathlib import Path
from typing import Tuple, Optional


# Keywords for auto-detection
BENEFICIARY_KEYWORDS = [
    "student", "population", "people", "beneficiary",
    "household", "farmer", "patient", "citizen",
    "affected", "family", "user", "worker",
    "count", "total", "number"
]

FUNDING_KEYWORDS = [
    "fund", "budget", "aid", "grant", "allocation",
    "spend", "relief", "subsidy", "donation", "amount",
    "money", "rupee", "dollar", "financial"
]


def fuzzy_column_match(columns: list, keywords: list) -> Optional[str]:
    """
    Find a column that matches any keyword (case-insensitive, partial match).
    
    Args:
        columns: List of column names from DataFrame
        keywords: List of keywords to search for
    
    Returns:
        Name of the matched column, or None if no match found
    """
    for col in columns:
        col_lower = col.lower()
        for keyword in keywords:
            if keyword in col_lower:
                return col
    return None


def detect_columns(df: pd.DataFrame) -> Tuple[str, str]:
    """
    Auto-detect beneficiary and funding columns from any dataset.
    
    Args:
        df: Input DataFrame
    
    Returns:
        Tuple of (beneficiary_column, funding_column)
    
    Raises:
        ValueError: If columns cannot be detected
    """
    columns = df.columns.tolist()
    
    # Detect beneficiary column
    beneficiary_col = fuzzy_column_match(columns, BENEFICIARY_KEYWORDS)
    if not beneficiary_col:
        raise ValueError(
            f"Could not detect beneficiary column. "
            f"Please ensure your CSV has a column like: {', '.join(BENEFICIARY_KEYWORDS[:5])}"
        )
    
    # Detect funding column
    funding_col = fuzzy_column_match(columns, FUNDING_KEYWORDS)
    if not funding_col:
        raise ValueError(
            f"Could not detect funding column. "
            f"Please ensure your CSV has a column like: {', '.join(FUNDING_KEYWORDS[:5])}"
        )
    
    return beneficiary_col, funding_col


def load_ai_model():
    """
    Load the trained AI model from disk.
    
    Returns:
        Loaded model object
    
    Raises:
        FileNotFoundError: If model file doesn't exist
    """
    model_path = Path(__file__).parent.parent / "models" / "aid_model.pkl"
    
    if not model_path.exists():
        raise FileNotFoundError(
            f"AI model not found at {model_path}. "
            "Please train and save the model first."
        )
    
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    
    return model


def predict_ideal_funding(df: pd.DataFrame) -> pd.DataFrame:
    """
    Predict ideal funding allocation for any aid dataset.
    
    This function:
    1. Auto-detects beneficiary and funding columns
    2. Creates features expected by the AI model
    3. Predicts ideal funding amounts
    4. Adds prediction columns to the DataFrame
    
    Args:
        df: Input DataFrame with aid allocation data
    
    Returns:
        DataFrame with added columns:
            - Predicted_Ideal_Fund: AI-predicted ideal funding
            - Funding_Gap: Difference between predicted and current funding
    
    Raises:
        ValueError: If required columns cannot be detected
        FileNotFoundError: If AI model file doesn't exist
    """
    # Make a copy to avoid modifying original
    df = df.copy()
    
    # Step 1: Auto-detect columns
    beneficiary_col, funding_col = detect_columns(df)
    
    print(f"✓ Detected beneficiary column: {beneficiary_col}")
    print(f"✓ Detected funding column: {funding_col}")
    
    # Step 2: Create features
    df['Fund_per_Beneficiary'] = df[funding_col] / df[beneficiary_col].replace(0, 1)
    
    # Step 3: Prepare features for model (rename to match training)
    # Model was trained with these exact column names
    model_features = df[[beneficiary_col, funding_col, 'Fund_per_Beneficiary']].copy()
    model_features.columns = ['Students', 'Current_Fund', 'Fund_per_student']
    
    # Handle missing values
    model_features = model_features.fillna(model_features.median())
    
    # Step 4: Load model and predict
    try:
        model = load_ai_model()
        predictions = model.predict(model_features)
    except FileNotFoundError:
        # Fallback: Use simple rule-based prediction if model not available
        print("⚠️ AI model not found. Using rule-based fallback.")
        predictions = df[funding_col] * 1.15  # Simple 15% increase as fallback
    
    # Step 5: Add predictions to DataFrame
    df['Predicted_Ideal_Fund'] = predictions
    df['Funding_Gap'] = df['Predicted_Ideal_Fund'] - df[funding_col]
    
    # Add percentage gap for easier interpretation
    df['Gap_Percentage'] = (df['Funding_Gap'] / df[funding_col].replace(0, 1)) * 100
    
    return df


def get_funding_insights(df: pd.DataFrame) -> dict:
    """
    Generate insights from AI predictions.
    
    Args:
        df: DataFrame with predictions
    
    Returns:
        Dictionary with key insights
    """
    if 'Funding_Gap' not in df.columns:
        return {}
    
    total_gap = df['Funding_Gap'].sum()
    underfunded_count = (df['Funding_Gap'] > 0).sum()
    overfunded_count = (df['Funding_Gap'] < 0).sum()
    avg_gap_pct = df['Gap_Percentage'].mean()
    
    return {
        'total_funding_gap': total_gap,
        'underfunded_regions': underfunded_count,
        'overfunded_regions': overfunded_count,
        'average_gap_percentage': avg_gap_pct,
        'worst_underfunded': df.loc[df['Funding_Gap'].idxmax()] if not df.empty else None,
        'most_overfunded': df.loc[df['Funding_Gap'].idxmin()] if not df.empty else None
    }
