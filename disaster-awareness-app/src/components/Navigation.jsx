import React from 'react';
import { useNavigate } from 'react-router-dom';
import './Navigation.css';

const Navigation = ({ backPath, nextPath, nextDisabled = false, backDisabled = false, nextLabel = 'Next', backLabel = 'Back' }) => {
    const navigate = useNavigate();

    return (
        <div className="navigation-container">
            <button
                className="nav-button back-button"
                onClick={() => backPath && navigate(backPath)}
                disabled={backDisabled || !backPath}
            >
                ← {backLabel}
            </button>

            <button
                className="nav-button next-button"
                onClick={() => nextPath && navigate(nextPath)}
                disabled={nextDisabled || !nextPath}
            >
                {nextLabel} →
            </button>
        </div>
    );
};

export default Navigation;
