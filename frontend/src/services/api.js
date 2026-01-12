import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Intercept responses to handle errors
api.interceptors.response.use(
  response => response,
  error => {
    if (error.response) {
      // Server responded with error status
      const message = error.response.data?.message || error.response.data?.detail || error.message;
      throw new Error(message);
    } else if (error.request) {
      // Request made but no response
      throw new Error('Cannot connect to server. Please check if the API is running.');
    } else {
      // Something else happened
      throw new Error(error.message);
    }
  }
);

/**
 * Fetch weather forecast for a specific city
 * @param {string} cityName - City name (casablanca, benimellal, sale)
 * @returns {Promise<Object>} Forecast data with events
 */
export const fetchForecast = async (cityName) => {
  try {
    const response = await api.post('/forecast', {
      city_name: cityName.toLowerCase(),
      include_events: true
    });
    return response.data;
  } catch (error) {
    console.error('Error fetching forecast:', error);
    throw error;
  }
};

/**
 * Fetch list of available cities
 * @returns {Promise<Array>} List of cities with their status
 */
export const fetchAvailableCities = async () => {
  try {
    const response = await api.get('/cities');
    return response.data.cities || [];
  } catch (error) {
    console.error('Error fetching cities:', error);
    throw error;
  }
};

/**
 * Check API health status
 * @returns {Promise<Object>} Health status
 */
export const checkHealth = async () => {
  try {
    const response = await api.get('/health');
    return response.data;
  } catch (error) {
    console.error('Error checking health:', error);
    throw error;
  }
};

export default api;
