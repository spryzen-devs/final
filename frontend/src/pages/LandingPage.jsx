import React from 'react';
import Navigation from '../components/Navigation';
import { disasterFrequency, monthlyDisasters } from '../data/disasterData';
import { stateImpactData } from '../data/stateData';
import { precautionsData } from '../data/precautions';
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import './LandingPage.css';

const LandingPage = () => {
    return (
        <div className="landing-page">
            <header className="hero-section">
                <h1>🌍 Disaster Awareness India</h1>
                <p className="tagline">Understanding disasters, saving lives, building resilience</p>
            </header>

            {/* Dashboard 1: Disaster Frequency */}
            <section className="dashboard-section">
                <h2>📊 Dashboard 1: Disaster Frequency Analysis</h2>

                <div className="chart-container">
                    <div className="chart-box">
                        <h3>Most Common Disasters in India</h3>
                        <ResponsiveContainer width="100%" height={300}>
                            <BarChart data={disasterFrequency}>
                                <CartesianGrid strokeDasharray="3 3" />
                                <XAxis dataKey="type" />
                                <YAxis />
                                <Tooltip />
                                <Legend />
                                <Bar dataKey="count" fill="#2E7D32" name="Number of Occurrences" />
                            </BarChart>
                        </ResponsiveContainer>
                    </div>

                    <div className="chart-box">
                        <h3>Monthly Disaster Occurrences</h3>
                        <ResponsiveContainer width="100%" height={300}>
                            <LineChart data={monthlyDisasters}>
                                <CartesianGrid strokeDasharray="3 3" />
                                <XAxis dataKey="month" />
                                <YAxis />
                                <Tooltip />
                                <Legend />
                                <Line type="monotone" dataKey="count" stroke="#1976D2" strokeWidth={2} name="Disaster Count" />
                            </LineChart>
                        </ResponsiveContainer>
                    </div>
                </div>

                <div className="insights">
                    <p>💡 <strong>Key Insight:</strong> Floods are the most common disaster in India, with peak occurrences during monsoon months (June-August).</p>
                </div>
            </section>

            {/* Dashboard 2: Disaster Impact */}
            <section className="dashboard-section">
                <h2>🗺️ Dashboard 2: State-Wise Disaster Impact</h2>

                <div className="chart-box">
                    <h3>Most Affected Indian States</h3>
                    <ResponsiveContainer width="100%" height={350}>
                        <BarChart data={stateImpactData} layout="horizontal">
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis type="number" />
                            <YAxis dataKey="name" type="category" width={120} />
                            <Tooltip />
                            <Legend />
                            <Bar dataKey="disasters" fill="#FF9800" name="Annual Disasters" />
                        </BarChart>
                    </ResponsiveContainer>
                </div>

                <div className="state-cards-container">
                    <h3>Disaster Types by State</h3>
                    <div className="state-cards">
                        {stateImpactData.slice(0, 6).map((state) => (
                            <div key={state.name} className="state-card">
                                <h4>{state.name}</h4>
                                <p className="disaster-count">{state.disasters} disasters/year</p>
                                <p className="main-type">Primary: <strong>{state.mainType}</strong></p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Precautions Section */}
            <section className="precautions-section">
                <h2>🛡️ Disaster Precautions & Safety Tips</h2>
                <p className="section-subtitle">Be prepared, stay safe</p>

                <div className="precautions-grid">
                    {precautionsData.map((precaution) => (
                        <div key={precaution.id} className="precaution-card" style={{ borderLeftColor: precaution.color }}>
                            <div className="precaution-header">
                                <span className="precaution-icon">{precaution.icon}</span>
                                <h3>{precaution.type}</h3>
                            </div>
                            <ul className="precaution-list">
                                {precaution.tips.map((tip, index) => (
                                    <li key={index}>{tip}</li>
                                ))}
                            </ul>
                        </div>
                    ))}
                </div>
            </section>

            {/* CTA Buttons */}
            <section className="cta-section">
                <div className="cta-buttons">
                    <button className="cta-button primary-cta" onClick={() => window.location.href = '/auth'}>
                        🔐 Register / Login
                    </button>
                    <button className="cta-button secondary-cta" onClick={() => window.location.href = '/donation'}>
                        ❤️ Donate Now
                    </button>
                </div>
            </section>

            <Navigation
                backPath={null}
                nextPath="/auth"
                backDisabled={true}
            />
        </div>
    );
};

export default LandingPage;
