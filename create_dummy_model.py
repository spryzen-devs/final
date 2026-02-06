"""
Dummy AI model for testing purposes.
Replace this with your actual trained model.
"""

import pickle
import numpy as np
from pathlib import Path


class DummyAidModel:
    """
    Simple rule-based model that predicts ideal funding.
    
    In production, replace this with your actual ML model
    (Random Forest, XGBoost, Neural Network, etc.)
    """
    
    def predict(self, X):
        """
        Predict ideal funding based on features.
        
        Current logic:
        - Base on beneficiary count and current funding
        - Adjust based on funding per beneficiary ratio
        """
        # X columns: ['Students', 'Current_Fund', 'Fund_per_student']
        
        students = X.iloc[:, 0].values
        current_fund = X.iloc[:, 1].values
        fund_per_student = X.iloc[:, 2].values
        
        # Simple prediction logic:
        # Ideal = base_amount * beneficiaries + adjustment
        base_per_beneficiary = np.median(fund_per_student)
        
        # Calculate ideal funding
        # If current funding is too low (<50% of median), increase it
        # If current funding is adequate, maintain with slight adjustment
        ideal_fund = np.zeros(len(students))
        
        for i in range(len(students)):
            if fund_per_student[i] < base_per_beneficiary * 0.5:
                # Severely underfunded - significant increase needed
                ideal_fund[i] = students[i] * base_per_beneficiary
            elif fund_per_student[i] < base_per_beneficiary * 0.8:
                # Somewhat underfunded - moderate increase
                ideal_fund[i] = current_fund[i] * 1.3
            elif fund_per_student[i] > base_per_beneficiary * 1.5:
                # Overfunded - slight decrease
                ideal_fund[i] = current_fund[i] * 0.9
            else:
                # Adequately funded - maintain
                ideal_fund[i] = current_fund[i] * 1.05
        
        return ideal_fund


# Create and save dummy model
if __name__ == "__main__":
    model = DummyAidModel()
    
    # Create models directory
    models_dir = Path(__file__).parent.parent / "models"
    models_dir.mkdir(exist_ok=True)
    
    # Save model
    model_path = models_dir / "aid_model.pkl"
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    
    print(f"✓ Dummy AI model saved to: {model_path}")
    print("  Replace this with your actual trained model in production.")
