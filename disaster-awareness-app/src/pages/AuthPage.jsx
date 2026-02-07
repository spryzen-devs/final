import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Navigation from '../components/Navigation';
import './AuthPage.css';

const AuthPage = () => {
    const navigate = useNavigate();
    const [isLogin, setIsLogin] = useState(true);
    const [formData, setFormData] = useState({
        email: '',
        password: '',
        confirmPassword: '',
        role: 'user'
    });

    const handleSubmit = (e) => {
        e.preventDefault();

        if (!isLogin && formData.password !== formData.confirmPassword) {
            alert('Passwords do not match!');
            return;
        }

        // Store user info in localStorage (demo only)
        const userData = {
            email: formData.email,
            role: formData.role,
            loginTime: new Date().toISOString()
        };

        localStorage.setItem('user', JSON.stringify(userData));

        alert(isLogin ? 'Login successful!' : 'Registration successful!');
        navigate('/dashboard');
    };

    const handleChange = (e) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value
        });
    };

    return (
        <div className="auth-page">
            <div className="auth-container">
                <h1>🔐 {isLogin ? 'Login' : 'Register'}</h1>
                <p className="auth-subtitle">Join the disaster awareness community</p>

                <div className="auth-tabs">
                    <button
                        className={`tab-button ${isLogin ? 'active' : ''}`}
                        onClick={() => setIsLogin(true)}
                    >
                        Login
                    </button>
                    <button
                        className={`tab-button ${!isLogin ? 'active' : ''}`}
                        onClick={() => setIsLogin(false)}
                    >
                        Register
                    </button>
                </div>

                <form onSubmit={handleSubmit} className="auth-form">
                    <div className="form-group">
                        <label htmlFor="email">Email Address</label>
                        <input
                            type="email"
                            id="email"
                            name="email"
                            value={formData.email}
                            onChange={handleChange}
                            required
                            placeholder="Enter your email"
                        />
                    </div>

                    <div className="form-group">
                        <label htmlFor="password">Password</label>
                        <input
                            type="password"
                            id="password"
                            name="password"
                            value={formData.password}
                            onChange={handleChange}
                            required
                            placeholder="Enter your password"
                            minLength="6"
                        />
                    </div>

                    {!isLogin && (
                        <>
                            <div className="form-group">
                                <label htmlFor="confirmPassword">Confirm Password</label>
                                <input
                                    type="password"
                                    id="confirmPassword"
                                    name="confirmPassword"
                                    value={formData.confirmPassword}
                                    onChange={handleChange}
                                    required
                                    placeholder="Confirm your password"
                                    minLength="6"
                                />
                            </div>

                            <div className="form-group">
                                <label htmlFor="role">User Role</label>
                                <select
                                    id="role"
                                    name="role"
                                    value={formData.role}
                                    onChange={handleChange}
                                    required
                                >
                                    <option value="user">Normal User</option>
                                    <option value="ngo">NGO / Organization</option>
                                </select>
                            </div>
                        </>
                    )}

                    <button type="submit" className="submit-button">
                        {isLogin ? '🚀 Login' : '📝 Register'}
                    </button>
                </form>

                <p className="auth-footer">
                    {isLogin ? "Don't have an account? " : "Already have an account? "}
                    <button
                        className="toggle-link"
                        onClick={() => setIsLogin(!isLogin)}
                    >
                        {isLogin ? 'Register here' : 'Login here'}
                    </button>
                </p>
            </div>

            <Navigation
                backPath="/"
                nextPath="/dashboard"
                nextLabel="Skip to Dashboard"
            />
        </div >
    );
};

export default AuthPage;
