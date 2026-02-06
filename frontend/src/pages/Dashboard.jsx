import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Navigation from '../components/Navigation';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import './Dashboard.css';

const trendData = [
    { month: 'Jul', disasters: 58 },
    { month: 'Aug', disasters: 62 },
    { month: 'Sep', disasters: 48 },
    { month: 'Oct', disasters: 32 },
    { month: 'Nov', disasters: 28 },
    { month: 'Dec', disasters: 14 }
];

const Dashboard = () => {
    const navigate = useNavigate();
    const [user, setUser] = useState(null);

    useEffect(() => {
        const userData = localStorage.getItem('user');
        if (userData) {
            setUser(JSON.parse(userData));
        } else {
            // Redirect to auth if not logged in
            navigate('/auth');
        }
    }, [navigate]);

    if (!user) {
        return <div>Loading...</div>;
    }

    return (
        <div className="dashboard-page">
            <header className="dashboard-header">
                <h1>Welcome back, {user.email}! 👋</h1>
                <p className="user-role">Role: <strong>{user.role === 'ngo' ? 'NGO / Organization' : 'Normal User'}</strong></p>
            </header>

            <div className="dashboard-content">
                <section className="summary-cards">
                    <div className="summary-card green">
                        <div className="card-icon">🗺️</div>
                        <div className="card-content">
                            <h3>29</h3>
                            <p>Disaster-Prone States</p>
                        </div>
                    </div>

                    <div className="summary-card blue">
                        <div className="card-icon">📈</div>
                        <div className="card-content">
                            <h3>365</h3>
                            <p>Annual Disasters</p>
                        </div>
                    </div>

                    <div className="summary-card orange">
                        <div className="card-icon">🤝</div>
                        <div className="card-content">
                            <h3>8</h3>
                            <p>Active NGOs</p>
                        </div>
                    </div>

                    <div className="summary-card purple">
                        <div className="card-icon">❤️</div>
                        <div className="card-content">
                            <h3>45M+</h3>
                            <p>People Helped</p>
                        </div>
                    </div>
                </section>

                <section className="trends-section">
                    <h2>📊 Recent Disaster Trends (Last 6 Months)</h2>
                    <div className="chart-container">
                        <ResponsiveContainer width="100%" height={300}>
                            <LineChart data={trendData}>
                                <CartesianGrid strokeDasharray="3 3" />
                                <XAxis dataKey="month" />
                                <YAxis />
                                <Tooltip />
                                <Legend />
                                <Line
                                    type="monotone"
                                    dataKey="disasters"
                                    stroke="#2E7D32"
                                    strokeWidth={3}
                                    name="Disaster Count"
                                />
                            </LineChart>
                        </ResponsiveContainer>
                    </div>
                    <p className="trend-insight">
                        💡 Disaster frequency is decreasing as we move out of monsoon season.
                    </p>
                </section>

                <section className="quick-actions">
                    <h2>🚀 Quick Actions</h2>
                    <div className="action-buttons">
                        <button className="action-button" onClick={() => alert('Detailed analysis coming soon!')}>
                            📈 View Detailed Analysis
                        </button>
                        <button className="action-button primary" onClick={() => navigate('/donation')}>
                            ❤️ Go to Donation Page
                        </button>
                    </div>
                </section>
            </div>

            <Navigation
                backPath="/auth"
                nextPath="/donation"
            />
        </div>
    );
};

export default Dashboard;
