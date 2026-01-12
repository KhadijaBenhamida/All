import React from 'react';
import { format } from 'date-fns';
import './ForecastDisplay.css';

const WEATHER_ICONS = {
  sunny: '☀️',
  cloudy: '☁️',
  rainy: '🌧️',
  stormy: '⛈️',
  windy: '💨',
  foggy: '🌫️'
};

function getWeatherIcon(day) {
  const precip = day.total_precipitation.value;
  const wind = day.mean_windSpeed.value;
  const visibility = day.mean_visibility.value;

  if (precip > 20) return WEATHER_ICONS.stormy;
  if (precip > 5) return WEATHER_ICONS.rainy;
  if (wind > 15) return WEATHER_ICONS.windy;
  if (visibility < 2) return WEATHER_ICONS.foggy;
  if (precip > 0.5) return WEATHER_ICONS.cloudy;
  return WEATHER_ICONS.sunny;
}

function ForecastDisplay({ forecast, metadata }) {
  if (!forecast || forecast.length === 0) {
    return (
      <div className="glass-card">
        <p>No forecast data available</p>
      </div>
    );
  }

  return (
    <div className="forecast-display glass-card">
      <h2>7-Day Detailed Forecast</h2>
      
      <div className="forecast-grid">
        {forecast.map((day, index) => (
          <div key={day.date} className="forecast-day-card">
            <div className="day-header">
              <div className="day-number">Day {index + 1}</div>
              <div className="day-date">{format(new Date(day.date), 'EEE, MMM d')}</div>
              <div className="weather-icon">{getWeatherIcon(day)}</div>
            </div>

            <div className="day-stats">
              <div className="stat-row temperature">
                <span className="stat-label">🌡️ Temperature</span>
                <div className="temp-range">
                  <span className="temp-max">{day.max_temperature.value}°C</span>
                  <span className="temp-sep">/</span>
                  <span className="temp-min">{day.min_temperature.value}°C</span>
                </div>
                <div className="temp-mean">Avg: {day.mean_temperature.value}°C</div>
              </div>

              <div className="stat-row">
                <span className="stat-label">💧 Precipitation</span>
                <span className="stat-value precipitation">
                  {day.total_precipitation.value} mm
                </span>
              </div>

              <div className="stat-row">
                <span className="stat-label">💨 Wind Speed</span>
                <span className="stat-value">
                  {day.mean_windSpeed.value} m/s 
                  <span className="stat-unit">({(day.mean_windSpeed.value * 3.6).toFixed(1)} km/h)</span>
                </span>
              </div>

              <div className="stat-row">
                <span className="stat-label">🌫️ Visibility</span>
                <span className="stat-value">
                  {day.mean_visibility.value} km
                </span>
              </div>

              <div className="stat-row">
                <span className="stat-label">💦 Dew Point</span>
                <span className="stat-value">
                  {day.mean_dewPoint.value}°C
                </span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default ForecastDisplay;
