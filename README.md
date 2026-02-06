# 🌍 Disaster Aid Platform

**Production-ready full-stack platform for disaster management and fair aid distribution in India**

A complete system combining disaster awareness dashboards, AI-powered funding predictions, fairness analysis, and aid reallocation capabilities.

---

## 🏗️ Architecture

```
disasteraid/
│
├── frontend/          # React (Vite) - User Interface
│   ├── Landing Page   # Public dashboards & precautions
│   ├── Auth Page      # Login/Register
│   ├── Dashboard      # Post-login analytics
│   └── Donation Page  # NGO & direct donations
│
└── backend/           # Python - API & Logic
    ├── FastAPI        # REST API (Production)
    ├── Streamlit      # Testing Interface
    ├── AI Model       # Funding predictions
    ├── CSV Merger     # Multi-file processing
    └── Fairness Engine # Aid distribution analysis
```

**Communication:** Frontend ↔ REST API ↔ Backend

---

## ⚡ Quick Start

### Prerequisites
- **Node.js 16+** and npm
- **Python 3.9+** and pip

### 1. Clone & Navigate
```bash
cd disasteraid
```

### 2. Start Backend
```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Run FastAPI server
python run_api.py
```
→ API runs on `http://localhost:8000`

### 3. Start Frontend (New Terminal)
```bash
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```
→ App runs on `http://localhost:5173`

### 4. Access Application
- **Frontend:** http://localhost:5173
- **API Docs:** http://localhost:8000/docs
- **Streamlit (Optional):** Run `python run_streamlit.py` → http://localhost:8501

---

## 🎯 Features

### Frontend (React)
✅ **Landing Page**
- Disaster frequency charts (Bar & Line)
- State-wise impact analysis
- Safety precautions for 4 disaster types
- Public access (no login required)

✅ **Authentication**
- Login/Register with role selection
- User or NGO account types
- Demo authentication (localStorage)

✅ **Dashboard**
- Post-login analytics
- Summary cards with statistics
- Recent disaster trends
- Quick action buttons

✅ **Donation Page**
- 8 verified NGOs
- 4 direct help categories
- Preset & custom donation amounts
- Modal-based donation flow

### Backend (Python)
✅ **REST API (FastAPI)**
- File upload & CSV merging
- AI funding predictions
- Fairness analysis
- Aid reallocation calculations
- Full Swagger documentation

✅ **AI Model**
- Auto-detects beneficiary & funding columns
- Predicts ideal aid allocation
- Calculates funding gaps
- Works with ANY aid dataset

✅ **Fairness Engine**
- 0-100 fairness score
- Identifies underfunded/overfunded regions
- Child-friendly explanations
- Before/after reallocation comparisons

✅ **Universal CSV Processing**
- Accepts 1-5 CSV files
- Auto-merges on common columns
- Schema-agnostic design
- Works with education, healthcare, disaster relief, etc.

---

## 🔌 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/health` | GET | Health check |
| `/api/upload` | POST | Upload & merge CSVs |
| `/api/predict` | POST | AI funding predictions |
| `/api/fairness` | POST | Fairness analysis |
| `/api/reallocate` | POST | Aid reallocation |

Full documentation: http://localhost:8000/docs

---

## 📁 Project Structure

```
disasteraid/
│
├── frontend/
│   ├── src/
│   │   ├── components/      # Reusable UI components
│   │   ├── pages/           # Page components
│   │   │   ├── LandingPage.jsx
│   │   │   ├── AuthPage.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   └── DonationPage.jsx
│   │   ├── data/            # Static demo data
│   │   ├── services/        # API client
│   │   │   └── api.js       # Backend communication
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   ├── .env
│   └── README.md
│
├── backend/
│   ├── app/
│   │   ├── main.py          # Streamlit app
│   │   ├── api.py           # FastAPI endpoints
│   │   ├── models.py
│   │   └── demo_data.py
│   ├── src/
│   │   ├── csv_merger.py
│   │   ├── fairness.py
│   │   ├── allocation.py
│   │   ├── ai_funding_model.py
│   │   └── ...
│   ├── models/
│   │   └── aid_model.pkl    # AI model
│   ├── data/
│   │   └── india_states.geojson
│   ├── run_api.py
│   ├── run_streamlit.py
│   ├── requirements.txt
│   ├── .env
│   └── README.md
│
└── README.md                 # This file
```

---

## 🛠️ Technology Stack

### Frontend
- React 18+
- Vite
- React Router v6
- Recharts
- CSS Modules

### Backend
- FastAPI
- Streamlit
- Pandas
- Scikit-learn
- Plotly
- Uvicorn

---

## 🧪 Testing

### Test Frontend Only (Static Data)
```bash
cd frontend
npm run dev
```
Navigate through pages - uses demo data from `src/data/`

### Test Full Stack
1. Start backend: `cd backend && python run_api.py`
2. Start frontend: `cd frontend && npm run dev`
3. Upload CSV files and test API integration

### Test Streamlit Interface
```bash
cd backend
python run_streamlit.py
```
Test CSV uploads, fairness analysis, and visualizations

---

## 📊 Sample Data

### Test Files Included
- Disaster frequency data
- State-wise impact data
- NGO information
- Precautions data

### Upload Your Own Data
Backend accepts any CSV with:
- Beneficiary column (students, population, affected, etc.)
- Funding column (budget, aid, allocation, etc.)

---

## 🚀 Deployment

### Frontend Deployment (Vercel/Netlify)
```bash
cd frontend
npm run build
# Deploy dist/ folder
```

Set environment variable:
- `VITE_API_URL=https://your-api-domain.com`

### Backend Deployment (Heroku/AWS/GCP)
```bash
cd backend
# Deploy with Dockerfile or:
uvicorn app.api:app --host 0.0.0.0 --port $PORT
```

### Environment Variables
**Frontend (.env):**
```
VITE_API_URL=http://localhost:8000
```

**Backend (.env):**
```
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:5173
MODEL_PATH=models/aid_model.pkl
```

---

## 📈 Workflow

```mermaid
graph LR
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[CSV Merger]
    C --> E[AI Model]
    C --> F[Fairness Engine]
    C --> G[Reallocation]
    D --> H[Merged Data]
    E --> I[Predictions]
    F --> J[Fairness Score]
    G --> K[Reallocated Aid]
    H --> B
    I --> B
    J --> B
    K --> B
```

---

## 🎓 Use Cases

1. **Education Aid** - Analyze school funding fairness
2. **Disaster Relief** - Distribute emergency aid equitably
3. **Healthcare** - Allocate medical budgets fairly
4. **NGO Operations** - Track and optimize donations
5. **Government** - Policy-making with fairness metrics

---

## 🔐 Security Notes

- **Demo Authentication:** Current auth is for demonstration only
- **Production:** Implement proper JWT/OAuth
- **CORS:** Configure allowed origins in production
- **API Keys:** Add authentication for API endpoints
- **Data Privacy:** Ensure CSV data is handled securely

---

## 📝 Development Notes

### Adding New Features
1. **Frontend:** Add page in `frontend/src/pages/`
2. **Backend:** Add endpoint in `backend/app/api.py`
3. **API Client:** Add method in `frontend/src/services/api.js`

### Modifying AI Model
1. Train new model
2. Save as `.pkl` in `backend/models/`
3. Update `backend/src/ai_funding_model.py` if needed

### Adding Data Sources
- Frontend: Add to `frontend/src/data/`
- Backend: Add to `backend/data/`

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 📄 License

This project is for educational and demonstration purposes.

---

## 👥 Team

Built for disaster management and fair aid distribution in India.

---

## 🆘 Support

- **Frontend Issues:** See `frontend/README.md`
- **Backend Issues:** See `backend/README.md`
- **API Documentation:** http://localhost:8000/docs

---

## 🎉 Acknowledgments

- Disaster data based on India-specific patterns
- NGO information is sample data for demonstration
- Safety precautions from standard disaster management guidelines

---

**Status:** Production-Ready ✅  
**Version:** 1.0.0  
**Last Updated:** 2026-02-06
