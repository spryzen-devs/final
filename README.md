# 🌍 Disaster & Education Fair Aid Platform

**Production-ready full-stack platform for disaster management and fair aid distribution in India**

A complete system merging the "Education Fair Aid" fairness engine with modern disaster awareness dashboards, AI-powered funding predictions, and a React + FastAPI architecture.

---

## 🏗️ Architecture

```
edu-fair-aid/
│
├── frontend/          # React (Vite) - User Interface
│   ├── Landing Page   # Public dashboards & precautions
│   ├── Auth Page      # Login/Register
│   ├── Dashboard      # Post-login analytics
│   └── Donation Page  # NGO & direct donations
│
└── backend/           # Python - API & Logic
    ├── FastAPI        # REST API (Production)
    ├── Streamlit      # Testing Interface (Legacy/Internal)
    ├── AI Model       # Funding predictions
    ├── CSV Merger     # Multi-file processing
    └── Fairness Engine # Aid distribution analysis
```

---

## 🎯 Features

### 🌟 Education Fair Aid (Core Logic)
- **Universal CSV Reader** – Any CSV, any columns, handles missing values
- **Semantic Mapping** – Infers column meaning (region, aid, population, poverty, etc.)
- **Fairness Measurement** – 0–100 score based on need-adjusted aid per student
- **Conservative Reallocation** – Safely improves distribution fairness
- **Disaster Mode** – Reprioritizes crisis-affected areas

### 🗺️ Disaster Awareness (New Frontend)
- **Interactive Dashboards** – State-wise impact analysis and frequency charts
- **Safety Precautions** – Child-friendly safety guides for major disasters
- **AI Funding Predictor** – AI-powered ideal aid allocation based on historical patterns
- **NGO Integration** – Verified NGO directory and donation workflows

---

## ⚡ Quick Start

### 1. Backend (Python 3.10+)
```bash
cd backend
pip install -r requirements.txt
python run_api.py  # Runs FastAPI (Port 8000)
# or
python run_streamlit.py  # Runs Streamlit Dashboard (Port 8501)
```

### 2. Frontend (Node.js 16+)
```bash
cd frontend
npm install
npm run dev
```
→ App runs on `http://localhost:5173`

---

## 🔌 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/predict` | POST | AI funding predictions |
| `/api/fairness` | POST | Fairness analysis |
| `/api/reallocate` | POST | Aid reallocation |

Full documentation: `http://localhost:8000/docs`

---

## 📄 License
Educational demonstration purposes.
