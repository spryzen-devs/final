/**
 * API Service - Frontend communication with backend
 * 
 * All backend API calls go through this service layer.
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Upload and merge CSV files
 * @param {FileList|File[]} files - CSV files to upload
 * @returns {Promise<Object>} Merged data and metadata
 */
export const uploadFiles = async (files) => {
    const formData = new FormData();

    // Add all files to form data
    Array.from(files).forEach(file => {
        formData.append('files', file);
    });

    const response = await fetch(`${API_BASE_URL}/api/upload`, {
        method: 'POST',
        body: formData
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Upload failed');
    }

    return response.json();
};

/**
 * Predict ideal funding using AI model
 * @param {Array} data - CSV data records
 * @returns {Promise<Object>} Predictions and insights
 */
export const predictFunding = async (data) => {
    const response = await fetch(`${API_BASE_URL}/api/predict`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ data })
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Prediction failed');
    }

    return response.json();
};

/**
 * Analyze fairness of aid distribution
 * @param {Array} data - CSV data records
 * @param {Object} columnMapping - Map of roles to columns
 * @returns {Promise<Object>} Fairness analysis results
 */
export const analyzeFairness = async (data, columnMapping = {}) => {
    const response = await fetch(`${API_BASE_URL}/api/fairness`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ data, column_mapping: columnMapping })
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Fairness analysis failed');
    }

    return response.json();
};

/**
 * Calculate aid reallocation
 * @param {Array} data - CSV data records
 * @param {string} strategy - Reallocation strategy (default: "conservative")
 * @returns {Promise<Object>} Reallocation results
 */
export const reallocateAid = async (data, strategy = 'conservative') => {
    const response = await fetch(`${API_BASE_URL}/api/reallocate`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ data, strategy })
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Reallocation failed');
    }

    return response.json();
};

/**
 * Check API health
 * @returns {Promise<Object>} Health status
 */
export const checkHealth = async () => {
    const response = await fetch(`${API_BASE_URL}/api/health`);

    if (!response.ok) {
        throw new Error('API health check failed');
    }

    return response.json();
};

// Export as default object
const api = {
    uploadFiles,
    predictFunding,
    analyzeFairness,
    reallocateAid,
    checkHealth
};

export default api;
