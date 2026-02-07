import React from 'react';

// Temporary test component
const TestPage = () => {
    return (
        <div style={{
            minHeight: '100vh',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'center',
            alignItems: 'center',
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white',
            fontFamily: 'Arial, sans-serif',
            padding: '2rem'
        }}>
            <h1 style={{ fontSize: '3rem', marginBottom: '1rem' }}>🌍 React App is Working!</h1>
            <p style={{ fontSize: '1.5rem', marginBottom: '2rem' }}>Disaster Awareness Platform</p>

            <div style={{
                background: 'white',
                color: '#333',
                padding: '2rem',
                borderRadius: '12px',
                maxWidth: '600px',
                textAlign: 'left'
            }}>
                <h2>Test Status:</h2>
                <ul>
                    <li>✅ React is rendering</li>
                    <li>✅ CSS styles are working</li>
                    <li>✅ Vite dev server is running</li>
                </ul>

                <h3 style={{ marginTop: '1rem' }}>Navigation Test:</h3>
                <div style={{ display: 'flex', gap: '1rem', marginTop: '1rem' }}>
                    <button
                        onClick={() => window.location.href = '/auth'}
                        style={{
                            padding: '1rem 2rem',
                            background: '#2E7D32',
                            color: 'white',
                            border: 'none',
                            borderRadius: '8px',
                            cursor: 'pointer',
                            fontSize: '1rem'
                        }}
                    >
                        Go to Auth Page
                    </button>

                    <button
                        onClick={() => window.location.href = '/donation'}
                        style={{
                            padding: '1rem 2rem',
                            background: '#FF5722',
                            color: 'white',
                            border: 'none',
                            borderRadius: '8px',
                            cursor: 'pointer',
                            fontSize: '1rem'
                        }}
                    >
                        Go to Donation
                    </button>
                </div>
            </div>

            <p style={{ marginTop: '2rem', opacity: 0.8 }}>
                If you can see this, the React app is working correctly!
            </p>
        </div>
    );
};

export default TestPage;
