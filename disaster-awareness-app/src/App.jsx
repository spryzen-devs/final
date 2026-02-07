import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import LandingPage from './pages/LandingPage';
import TestPage from './pages/TestPage';
import AuthPage from './pages/AuthPage';
import Dashboard from './pages/Dashboard';
import DonationPage from './pages/DonationPage';
import './App.css';

function App() {
  return (
    <Router>
      <div className="App">
        <Routes>
          <Route path="/" element={<TestPage />} />
          <Route path="/auth" element={<AuthPage />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/donation" element={<DonationPage />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
