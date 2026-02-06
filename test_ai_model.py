"""
Test script for AI funding model with sample data.
"""

import pandas as pd
from src.ai_funding_model import predict_ideal_funding, get_funding_insights

# Create sample aid dataset (works for ANY type of aid)
sample_data = {
    'Region': ['Bihar', 'Odisha', 'Kerala', 'Punjab', 'Assam', 'Gujarat'],
    'Population': [120000, 100000, 80000, 90000, 110000, 95000],
    'Current_Fund': [50000, 60000, 80000, 85000, 45000, 90000],
}

df = pd.DataFrame(sample_data)

print("=" * 60)
print("AI FUNDING MODEL TEST")
print("=" * 60)
print("\nOriginal Data:")
print(df)

print("\n" + "=" * 60)
print("Running AI Prediction...")
print("=" * 60)

# Run prediction
result_df = predict_ideal_funding(df)

print("\nPredictions Added:")
print(result_df[['Region', 'Population', 'Current_Fund', 'Predicted_Ideal_Fund', 'Funding_Gap', 'Gap_Percentage']])

print("\n" + "=" * 60)
print("AI Insights:")
print("=" * 60)

insights = get_funding_insights(result_df)
for key, value in insights.items():
    if key not in ['worst_underfunded', 'most_overfunded']:
        print(f"{key}: {value}")

print("\n✓ AI Model Test Completed Successfully!")
