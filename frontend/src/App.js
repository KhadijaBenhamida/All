import React, { useState, useEffect } from 'react';
import './App.css';
import CitySelector from './components/CitySelector';
import ForecastDisplay from './components/ForecastDisplay';
import EventAlerts from './components/EventAlerts';
import ForecastChart from './components/ForecastChart';
import { fetchForecast, fetchAvailableCities } from './services/api';

function App() {
  const [selectedCity, setSelectedCity] = useState('casablanca');
  const [forecastData, setForecastData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [availableCities, setAvailableCities] = useState([]);

  // Load available cities on mount
  useEffect(() => {
    const loadCities = async () => {
      try {
        const cities = await fetchAvailableCities();
        setAvailableCities(cities);
      } catch (err) {
        console.error('Failed to load cities:', err);
        setAvailableCities([
          { city: 'casablanca', status: 'ready' },
          { city: 'benimellal', status: 'ready' },
          { city: 'sale', status: 'ready' }
        ]);
      }
    };
    loadCities();
  }, []);

  // Load forecast for selected city
  useEffect(() => {
    const loadForecast = async () => {
      if (!selectedCity) return;
      
      setLoading(true);
      setError(null);
      
      try {
        const data = await fetchForecast(selectedCity);
        setForecastData(data);
      } catch (err) {
        setError(err.message || 'Failed to load forecast');
        setForecastData(null);
      } finally {
        setLoading(false);
      }
    };

    loadForecast();
  }, [selectedCity]);

  return (
    <div className="App">
      <header className="app-header">
        <div className="container">
          <h1>🌤️ Morocco Weather Forecast</h1>
          <p className="subtitle">AI-Powered 7-Day Weather Predictions with Extreme Event Detection</p>
        </div>
      </header>

      <main className="container">
        <CitySelector
          cities={availableCities}
          selectedCity={selectedCity}
          onCityChange={setSelectedCity}
        />

        {loading && (
          <div className="loading-container glass-card">
            <div className="loading-spinner"></div>
            <p>Loading forecast for {selectedCity}...</p>
          </div>
        )}

        {error && (
          <div className="error-message">
            <strong>Error:</strong> {error}
          </div>
        )}

        {forecastData && !loading && (
          <>
            {/* Extreme Event Alerts - Top Priority */}
            {forecastData.events?.summary?.total_events > 0 && (
              <EventAlerts events={forecastData.events} />
            )}

            {/* Forecast Visualization */}
            <ForecastChart forecast={forecastData.forecast} />

            {/* Detailed Forecast Table */}
            <ForecastDisplay 
              forecast={forecastData.forecast}
              metadata={forecastData.metadata}
            />

            {/* Metadata Footer */}
            <div className="metadata-footer glass-card">
              <div className="metadata-grid">
                <div>
                  <strong>Model:</strong> {forecastData.metadata.model}
                </div>
                <div>
                  <strong>Forecast Period:</strong> {forecastData.metadata.forecast_period.start} to {forecastData.metadata.forecast_period.end}
                </div>
                <div>
                  <strong>Generated:</strong> {new Date(forecastData.metadata.generated_at).toLocaleString()}
                </div>
                <div>
                  <strong>Training Data:</strong> {forecastData.metadata.location_data_range.total_days} days
                </div>
              </div>
            </div>
          </>
        )}
      </main>

      <footer className="app-footer">
        <div className="container">
          <p>© 2026 Morocco Weather Forecast System | Powered by LSTM Neural Networks</p>
        </div>
      </footer>
    </div>
  );
}

export default App;
