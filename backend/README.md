# Disaster Aid Platform - Backend

Python backend providing REST API and Streamlit testing interface for disaster aid fairness analysis.

## 🚀 Tech Stack

- **FastAPI** - REST API framework
- **Streamlit** - Testing/demo interface
- **Pandas** - Data processing
- **Scikit-learn** - AI model
- **Plotly** - Visualizations

## 📁 Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py          # Streamlit app (testing)
│   ├── api.py           # FastAPI endpoints
│   ├── models.py        # Data models
│   └── demo_data.py     # Sample data
├── src/
│   ├── csv_merger.py    # Multi-file CSV merge
│   ├── csv_reader.py    # Universal CSV reader
│   ├── fairness.py      # Fairness calculation
│   ├── allocation.py    # Aid reallocation
│   ├── ai_funding_model.py  # AI predictions
│   └── semantic_mapping.py   # Column detection
├── models/              # ML models (.pkl files)
├── data/                # Static data (GeoJSON, etc.)
├── .streamlit/          # Streamlit configuration
├── run_api.py           # FastAPI entry point
├── run_streamlit.py     # Streamlit entry point
├── requirements.txt     # Python dependencies
└── .env                 # Environment variables
```

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.9+
- pip

### Create Virtual Environment
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Environment Configuration
Edit `.env`:
```env
API_HOST=0.0.0.0
API_PORT=8000
STREAMLIT_PORT=8501
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
MODEL_PATH=models/aid_model.pkl
```

## 🎯 Running the Backend

### Option 1: FastAPI (Production API)
```bash
python run_api.py
```
→ API runs on `http://localhost:8000`  
→ Docs at `http://localhost:8000/docs`

### Option 2: Streamlit (Testing Interface)
```bash
python run_streamlit.py
```
→ App runs on `http://localhost:8501`

### Both Simultaneously
Use two terminal windows to run both services

## 📡 API Endpoints

### Health Check
```
GET /api/health
Response: {"status": "ok", "version": "1.0.0"}
```

### Upload & Merge CSVs
```
POST /api/upload
Content-Type: multipart/form-data
Body: files (1-5 CSV files)

Response:
{
  "success": true,
  "data": [...],
  "columns": [...],
  "rows": 100,
  "merge_metadata": {...}
}
```

### AI Prediction
```
POST /api/predict
Content-Type: application/json
Body: {"data": [...]}

Response:
{
  "success": true,
  "predictions": [...],
  "gaps": [...],
  "insights": {...}
}
```

### Fairness Analysis
```
POST /api/fairness
Content-Type: application/json
Body: {"data": [...], "column_mapping": {...}}

Response:
{
  "success": true,
  "fairness_score": 65.5,
  "underfunded_regions": [...],
  "overfunded_regions": [...]
}
```

### Aid Reallocation
```
POST /api/reallocate
Content-Type: application/json
Body: {"data": [...], "strategy": "conservative"}

Response:
{
  "success": true,
  "donor_regions": [...],
  "recipient_regions": [...],
  "transferred_amount": 1000000
}
```

## 🧠 AI Model

### Current Model
- Location: `models/aid_model.pkl`
- Type: Rule-based (placeholder)
- Purpose: Predict ideal funding

### Training Your Own Model
```python
from sklearn.ensemble import RandomForestRegressor
import pickle

# Train
model = RandomForestRegressor(n_estimators=100)
model.fit(X_train, y_train)

# Save
with open('models/aid_model.pkl', 'wb') as f:
    pickle.dump(model, f)
```

## ⚙️ Key Features

### 1. Universal CSV Processing
- Accepts ANY CSV format
- Auto-detects beneficiary columns (students, population, etc.)
- Auto-detects funding columns (budget, aid, etc.)
- Merges multiple files on common columns

### 2. AI-Powered Predictions
- Predicts ideal funding for each region
- Calculates funding gaps
- Provides statistical insights

### 3. Fairness Analysis
- 0-100 fairness score
- Identifies underfunded/overfunded regions
- Child-friendly explanations

### 4. Conservative Reallocation
- Suggests aid redistribution
- Before/after comparisons
- Detailed region-level breakdown

## 📦 Key Dependencies

```
fastapi==0.128.2
uvicorn[standard]==0.40.0
streamlit>=1.28.0
pandas>=2.0.0
scikit-learn>=1.3.0
plotly>=5.17.0
python-multipart==0.0.6
```

## 🧪 Testing

### Test API Health
```bash
curl http://localhost:8000/api/health
```

### Test File Upload
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "files=@sample.csv"
```

### Interactive API Docs
Visit `http://localhost:8000/docs` for Swagger UI

## 🔒 CORS Configuration

CORS is configured to allow requests from:
- `http://localhost:5173` (Vite dev server)
- `http://localhost:3000` (Alternative React port)

Edit `app/api.py` to add more origins

## 📝 Notes

- Streamlit and FastAPI share the same `src/` modules
- Both can run simultaneously on different ports
- Use Streamlit for rapid testing, FastAPI for production
- All CSV processing is schema-agnostic

## 🚀 Deployment

### Production API
```bash
uvicorn app.api:app --host 0.0.0.0 --port 8000
```

### With Gunicorn
```bash
gunicorn app.api:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Docker (Optional)
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "run_api.py"]
```

---

**Part of the Disaster Aid Platform**  
See main README for full system architecture
