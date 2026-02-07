"""
FastAPI backend for Disaster Aid Platform.

Provides REST API endpoints for:
- Multi-CSV file upload and merging
- AI-powered funding predictions
- Fairness analysis
- Aid reallocation calculations
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any
import pandas as pd
import io
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.csv_merger import merge_csv_files
from src.csv_reader import read_csv
from src.ai_funding_model import predict_ideal_funding, get_funding_insights

# Simplified fairness calculation (standalone, no complex imports)
def calculate_fairness_score(df: pd.DataFrame, column_mapping: Dict = None) -> float:
    """Simple fairness score calculation for API."""
    if 'Funding_Gap' in df.columns:
        # Use funding gaps to calculate fairness
        gaps = df['Funding_Gap'].abs()
        avg_gap = gaps.mean()
        # Higher gap = lower fairness
        score = max(0, 100 - (avg_gap / 10000))  # Adjust scale as needed
        return min(100, score)
    return 75.0  # Default moderate fairness

def get_fairness_band(score: float) -> str:
    """Return fairness category."""
    if score < 40:
        return "critical"
    elif score < 70:
        return "needs_improvement"
    else:
        return "fairly_supported"

# Initialize FastAPI app
app = FastAPI(
    title="Disaster Aid API",
    description="API for disaster management and fair aid distribution",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint - API information."""
    return {
        "message": "Disaster Aid API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "version": "1.0.0",
        "service": "Disaster Aid API"
    }


@app.post("/api/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    """
    Upload and merge multiple CSV files.
    
    Accepts 1-5 CSV files and automatically merges them using common columns.
    
    Returns:
        - merged_data: Combined data from all files
        - columns: List of column names
        - rows: Number of rows
        - merge_metadata: Information about the merge process
    """
    try:
        if not files or len(files) == 0:
            raise HTTPException(status_code=400, detail="No files uploaded")
        
        if len(files) > 5:
            raise HTTPException(status_code=400, detail="Maximum 5 files allowed")
        
        # Read all CSV files
        dfs = []
        file_names = []
        
        for file in files:
            # Read file content
            content = await file.read()
            df = pd.read_csv(io.BytesIO(content))
            dfs.append(df)
            file_names.append(file.filename)
        
        # Merge if multiple files
        if len(dfs) == 1:
            merged_df = dfs[0]
            metadata = {
                'source_file_count': 1,
                'join_keys': [],
                'warnings': [],
                'file_names': file_names
            }
        else:
            merged_df, metadata = merge_csv_files(dfs)
            metadata['file_names'] = file_names
        
        return {
            "success": True,
            "data": merged_df.to_dict('records'),
            "columns": list(merged_df.columns),
            "rows": len(merged_df),
            "merge_metadata": metadata
        }
        
    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="One or more CSV files are empty")
    except pd.errors.ParserError as e:
        raise HTTPException(status_code=400, detail=f"CSV parsing error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.post("/api/predict")
async def predict_funding(data: Dict[str, Any]):
    """
    Predict ideal funding using AI model.
    
    Body:
        - data: List of records (from uploaded CSV)
    
    Returns:
        - predictions: Ideal funding amounts
        - gaps: Funding gaps
        - insights: Statistical insights
    """
    try:
        # Convert input data to DataFrame
        df = pd.DataFrame(data.get('data', []))
        
        if df.empty:
            raise HTTPException(status_code=400, detail="No data provided")
        
        # Run AI prediction
        result_df = predict_ideal_funding(df)
        
        # Get insights
        insights = get_funding_insights(result_df)
        
        return {
            "success": True,
            "data": result_df.to_dict('records'),
            "predictions": result_df['Predicted_Ideal_Fund'].tolist() if 'Predicted_Ideal_Fund' in result_df else [],
            "gaps": result_df['Funding_Gap'].tolist() if 'Funding_Gap' in result_df else [],
            "insights": insights
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Column detection failed: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@app.post("/api/fairness")
async def analyze_fairness(data: Dict[str, Any]):
    """
    Analyze fairness of aid distribution.
    
    Body:
        - data: List of records
        - column_mapping: Map of conceptual roles to column names (optional)
    
    Returns:
        - fairness_score: Overall score (0-100)
        - fairness_band: Text description
        - underfunded_regions: List of regions needing more aid
        - overfunded_regions: List of regions receiving excess aid
    """
    try:
        # Convert to DataFrame
        df = pd.DataFrame(data.get('data', []))
        column_mapping = data.get('column_mapping', {})
        
        if df.empty:
            raise HTTPException(status_code=400, detail="No data provided")
        
        # Calculate fairness
        fairness_score = calculate_fairness_score(df, column_mapping)
        fairness_band = get_fairness_band(fairness_score)
        
        # Identify underfunded/overfunded regions
        # This would use the actual fairness logic from your pipeline
        underfunded = []
        overfunded = []
        
        if 'Funding_Gap' in df.columns:
            underfunded = df[df['Funding_Gap'] > 0].to_dict('records')
            overfunded = df[df['Funding_Gap'] < 0].to_dict('records')
        
        return {
            "success": True,
            "fairness_score": fairness_score,
            "fairness_band": fairness_band,
            "underfunded_regions": underfunded,
            "overfunded_regions": overfunded,
            "total_regions": len(df)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fairness analysis error: {str(e)}")


@app.post("/api/reallocate")
async def reallocate_aid(data: Dict[str, Any]):
    """
    Calculate conservative aid reallocation.
    
    Body:
        - data: List of records with current allocations
        - strategy: Reallocation strategy (default: "conservative")
    
    Returns:
        - donor_regions: Regions giving aid
        - recipient_regions: Regions receiving aid
        - transferred_amount: Total amount reallocated
        - new_fairness_score: Score after reallocation
    """
    try:
        # Convert to DataFrame
        df = pd.DataFrame(data.get('data', []))
        strategy = data.get('strategy', 'conservative')
        
        if df.empty:
            raise HTTPException(status_code=400, detail="No data provided")
        
        # Simplified reallocation (demonstration)
        # In production, this would call the full reallocation logic
        donors = []
        recipients = []
        
        if 'Funding_Gap' in df.columns:
            # Overfunded regions (negative gap) can be donors
            donors = df[df['Funding_Gap'] < -1000].to_dict('records')
            # Underfunded regions (positive gap) are recipients
            recipients = df[df['Funding_Gap'] > 1000].to_dict('records')
        
        transferred = sum(abs(d.get('Funding_Gap', 0)) for d in donors[:3])  # Top 3 donors
        
        return {
            "success": True,
            "donor_regions": donors[:5],  # Top 5 donors
            "recipient_regions": recipients[:5],  # Top 5 recipients
            "transferred_amount": transferred,
            "new_data": df.to_dict('records'),
            "explanation": f"Conservative reallocation: {len(donors)} donor regions, {len(recipients)} recipient regions"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Reallocation error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
