# Disaster Aid Platform - Frontend

React-based frontend for the Disaster Awareness and Fair Aid Distribution platform.

## 🚀 Tech Stack

- **React 18+**
- **Vite** - Build tool
- **React Router v6** - Navigation
- **Recharts** - Data visualization
- **Axios** - HTTP client (optional)

## 📁 Project Structure

```
frontend/
├── src/
│   ├── components/      # Reusable components
│   ├── pages/           # Page components
│   ├── data/            # Static demo data
│   ├── services/        # API communication layer
│   ├── App.jsx          # Main app with routing
│   └── main.jsx         # Entry point
├── public/              # Static assets
├── .env                 # Environment variables
└── package.json         # Dependencies
```

## 🛠️ Setup & Installation

### Prerequisites
- Node.js 16+ and npm

### Install Dependencies
```bash
cd frontend
npm install
```

### Environment Configuration
Create or edit `.env`:
```env
VITE_API_URL=http://localhost:8000
```

## 🎯 Running the App

### Development Server
```bash
npm run dev
```
→ App runs on `http://localhost:5173`

### Production Build
```bash
npm run build
```
→ Output in `dist/` folder

### Preview Production Build
```bash
npm run preview
```

## 📄 Pages

### 1. Landing Page (`/`)
Public page with:
- Dashboard 1: Disaster frequency analysis (bar & line charts)
- Dashboard 2: State-wise disaster impact
- Precautions section for 4 disaster types
- CTA buttons for Register/Login and Donate

### 2. Auth Page (`/auth`)
- Login/Register toggle
- Email & password fields
- Role selection (User / NGO)

### 3. Dashboard (`/dashboard`)
Post-login page with:
- Welcome message
- Summary cards (statistics)
- Recent trends chart
- Quick actions

### 4. Donation Page (`/donation`)
- Donate to NGOs section
- Direct help categories (Food, Medical, Shelter, Education)
- Donation modal with preset/custom amounts

## 🔌 API Integration

All backend communication goes through `src/services/api.js`:

```javascript
import api from './services/api';

// Upload CSV files
const result = await api.uploadFiles(files);

// Get AI predictions
const predictions = await api.predictFunding(data);

// Analyze fairness
const fairness = await api.analyzeFairness(data, columnMapping);

// Calculate reallocation
const reallocation = await api.reallocateAid(data);
```

## 🎨 Styling

- CSS Modules for component styles
- Global styles in `index.css`
- Responsive design with Flexbox/Grid

## 📦 Key Dependencies

```json
{
  "react": "^18.2.0",
  "react-router-dom": "^6.20.0",
  "recharts": "^2.10.0"
}
```

## 🧪 Testing

Currently uses static demo data. To test with backend:

1. Ensure backend is running on port 8000
2. Start frontend: `npm run dev`
3. Navigate through pages and test features

## 📝 Notes

- All demo data is in `src/data/`
- Navigation component handles Back/Next buttons
- LocalStorage used for demo authentication
- No real payment processing (demo only)

## 🚀 Deployment

### Vercel/Netlify
```bash
npm run build
# Deploy dist/ folder
```

### Environment Variables
Set `VITE_API_URL` to your production API URL

---

**Part of the Disaster Aid Platform**  
See main README for full system architecture
