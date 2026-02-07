# 🌍 Disaster Awareness India - React Web Application

A React-based web application for disaster awareness, analysis, and donation support in India.

## 🎯 Project Overview

This is a comprehensive disaster awareness platform that helps users understand disaster patterns in India, learn safety precautions, and contribute to relief efforts through donations.

## ✨ Features

### 📊 Page 1: Landing Page (Public)
- **Dashboard 1: Disaster Frequency Analysis**
  - Bar chart showing most common disasters in India
  - Line chart displaying monthly disaster occurrences
  - Key insights about disaster patterns

- **Dashboard 2: State-Wise Disaster Impact**
  - Horizontal bar chart of most affected states
  - State cards showing primary disaster types
  - Geographic distribution visualization

- **Disaster Precautions Section**
  - Safety tips for 4 major disaster types:
    - 🌊 Floods
    - 🌀 Cyclones
    - 🏔️ Earthquakes
    - ☀️ Heatwaves

- **Call-to-Action**  
  - Register/Login button
  - Donate Now button

### 🔐 Page 2: Authentication Page
- **Login Tab**
  - Email and password login
  
- **Register Tab**
  - Email and password registration
  - Role selection:
    - Normal User
    - NGO / Organization

### 📈 Page 3: Post-Login Dashboard
- Welcome message with user email and role
- **Summary Cards:**
  - Disaster-prone states count
  - Annual disasters
  - Active NGOs
  - People helped

- **Recent Trends Chart**
  - Last 6 months disaster trends
  - Line chart visualization

- **Quick Actions**
  - View detailed analysis
  - Go to donation page

### ❤️ Page 4: Donation Page
- **Section 1: Donate to NGOs**
  - 8 verified NGOs listed
  - Each showing:
    - NGO name and verification badge
    - Area of work
    - Disaster types supported
    - Location
    - Description

- **Section 2: Help People Directly**
  - 4 donation categories:
    - 🍲 Food & Supplies
    - 🏥 Medical Aid
    - 🏠 Shelter Support
    - 📚 Education Support
  - Each showing impact statement

- **Donation Modal**
  - Preset amounts: ₹500, ₹1000, ₹2000, ₹5000
  - Custom amount input
  - Confirmation dialog

## 🚀 Technology Stack

- **Frontend:** React 18+
- **Build Tool:** Vite
- **Routing:** React Router v6
- **Charts:** Recharts
- **Styling:** CSS Modules
- **Data:** Static JSON (no backend required)

## 📦 Installation

```bash
# Navigate to project directory
cd disaster-awareness-app

# Install dependencies
npm install

# Start development server
npm run dev
```

The app will be available at `http://localhost:5173`

## 📁 Project Structure

```
disaster-awareness-app/
├── src/
│   ├── components/
│   │   ├── Navigation.jsx      # Back/Next navigation component
│   │   └── Navigation.css
│   ├── pages/
│   │   ├── LandingPage.jsx     # Public landing page
│   │   ├── LandingPage.css
│   │   ├── AuthPage.jsx        # Login/Register page
│   │   ├── AuthPage.css
│   │   ├── Dashboard.jsx       # Post-login dashboard
│   │   ├── Dashboard.css
│   │   ├── DonationPage.jsx    # Donation page
│   │   └── DonationPage.css
│   ├── data/
│   │   ├── disasterData.js     # Disaster frequency data
│   │   ├── stateData.js        # State impact data
│   │   ├── precautions.js      # Safety precautions
│   │   └── ngoData.js          # NGO listings
│   ├── App.jsx                 # Main app with routing
│   ├── App.css
│   ├── main.jsx               # Entry point
│   └── index.css              # Global styles
└── package.json
```

## 🎨 Design Features

- **Clean, Modern UI**
- **Responsive Design**
- **Professional Color Scheme:**
  - Primary Green: #2E7D32 (hope, growth)
  - Secondary Blue: #1976D2 (trust)
  - Accent Orange: #FF9800 (urgency)
  - Donation Red: #FF5722 (action)

- **Visual Indicators:**
  - Color-coded disaster types
  - Gradient headers
  - Hover effects and transitions
  - Card-based layouts

## 🔄 Navigation Flow

```
Landing (/) → Auth (/auth) → Dashboard (/dashboard) → Donation (/donation) → Back to Home (/)
```

- Every page has Back and Next buttons
- Disabled states based on navigation rules
- Step-by-step user flow

## 📊 Sample Data Highlights

- **6 Disaster Types** with realistic annual counts
- **10 Most Affected States** with primary disaster types
- **8 Verified NGOs** with detailed information
- **12 Months** of disaster occurrence data
- **4 Direct Help Categories** with impact statements

## 🔒 Authentication

- Demo authentication using localStorage
- No real backend required
- User data persists across pages
- Role-based display (User vs NGO)

## 🎯 Use Cases

1. **Students:** Learn about disaster patterns and safety
2. **Donors:** Find NGOs and donate to causes
3. **NGOs:** Register and showcase their work
4. **Researchers:** Visualize disaster data
5. **General Public:** Understand disaster preparedness

## 🚧 Future Enhancements

- Real backend integration
- Payment gateway for actual donations
- Real-time disaster alerts
- User profiles and donation history
- Multi-language support
- Mobile app version

## 📝 Important Notes

- This is a **demo/awareness platform**
- Uses **static sample data only**
- No real payment processing
- Designed for educational and demonstration purposes
- Judge-friendly presentation

## 🙏 Acknowledgments

- Disaster data based on India-specific patterns
- NGO information is sample data for demonstration
- Safety precautions from standard disaster management guidelines

---

**Built with ❤️ for disaster awareness and community support**
