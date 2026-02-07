import React, { useState } from 'react';
import Navigation from '../components/Navigation';
import { ngoData, directHelpOptions } from '../data/ngoData';
import './DonationPage.css';

const DonationPage = () => {
    const [showModal, setShowModal] = useState(false);
    const [selectedOption, setSelectedOption] = useState(null);
    const [donationAmount, setDonationAmount] = useState('1000');

    const handleDonateClick = (option) => {
        setSelectedOption(option);
        setShowModal(true);
    };

    const handleConfirmDonation = () => {
        alert(`Thank you for donating ₹${donationAmount} to ${selectedOption.name || selectedOption.type}! 🙏`);
        setShowModal(false);
        setDonationAmount('1000');
    };

    return (
        <div className="donation-page">
            <header className="donation-header">
                <h1>❤️ Make a Difference</h1>
                <p>Your contribution helps save lives and rebuild communities</p>
            </header>

            <div className="donation-content">
                {/* Section 1: NGOs */}
                <section className="ngo-section">
                    <h2>🤝 Donate to Verified NGOs</h2>
                    <p className="section-desc">Support organizations working on ground for disaster relief</p>

                    <div className="ngo-grid">
                        {ngoData.map((ngo) => (
                            <div key={ngo.id} className="ngo-card">
                                <div className="ngo-header">
                                    <h3>{ngo.name}</h3>
                                    {ngo.verified && <span className="verified-badge">✓ Verified</span>}
                                </div>
                                <div className="ngo-info">
                                    <p className="ngo-area"><strong>Focus:</strong> {ngo.area}</p>
                                    <p className="ngo-disasters"><strong>Disasters:</strong> {ngo.disasterTypes}</p>
                                    <p className="ngo-location"><strong>Location:</strong> {ngo.location}</p>
                                    <p className="ngo-desc">{ngo.description}</p>
                                </div>
                                <button
                                    className="donate-button"
                                    onClick={() => handleDonateClick(ngo)}
                                >
                                    💚 Donate Now
                                </button>
                            </div>
                        ))}
                    </div>
                </section>

                {/* Section 2: Direct Help */}
                <section className="direct-help-section">
                    <h2>🎯 Help People Directly</h2>
                    <p className="section-desc">Choose where your donation makes the most impact</p>

                    <div className="help-options-grid">
                        {directHelpOptions.map((option) => (
                            <div key={option.id} className="help-card" style={{ borderTopColor: option.color }}>
                                <div className="help-icon">{option.icon}</div>
                                <h3>{option.type}</h3>
                                <p className="help-desc">{option.description}</p>
                                <p className="help-impact">
                                    <strong>Impact:</strong> {option.impact}
                                </p>
                                <button
                                    className="donate-button direct"
                                    onClick={() => handleDonateClick(option)}
                                    style={{ backgroundColor: option.color }}
                                >
                                    Donate for {option.type}
                                </button>
                            </div>
                        ))}
                    </div>
                </section>
            </div>

            {/* Donation Modal */}
            {showModal && (
                <div className="modal-overlay" onClick={() => setShowModal(false)}>
                    <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                        <button className="close-button" onClick={() => setShowModal(false)}>×</button>

                        <h2>💖 Complete Your Donation</h2>
                        <p className="modal-subtitle">
                            Donating to: <strong>{selectedOption.name || selectedOption.type}</strong>
                        </p>

                        <div className="amount-selector">
                            <label>Select Amount:</label>
                            <div className="preset-amounts">
                                {['500', '1000', '2000', '5000'].map((amount) => (
                                    <button
                                        key={amount}
                                        className={`amount-button ${donationAmount === amount ? 'active' : ''}`}
                                        onClick={() => setDonationAmount(amount)}
                                    >
                                        ₹{amount}
                                    </button>
                                ))}
                            </div>

                            <div className="custom-amount">
                                <label htmlFor="custom">Custom Amount:</label>
                                <input
                                    type="number"
                                    id="custom"
                                    value={donationAmount}
                                    onChange={(e) => setDonationAmount(e.target.value)}
                                    min="100"
                                    placeholder="Enter amount"
                                />
                            </div>
                        </div>

                        <button className="confirm-button" onClick={handleConfirmDonation}>
                            Confirm Donation of ₹{donationAmount}
                        </button>

                        <p className="modal-note">
                            ℹ️ This is a demo. No actual payment will be processed.
                        </p>
                    </div>
                </div>
            )}

            <Navigation
                backPath="/dashboard"
                nextPath="/"
                nextLabel="Back to Home"
            />
        </div>
    );
};

export default DonationPage;
