import React from 'react';
import './CitySelector.css';

const CITY_INFO = {
  casablanca: {
    name: 'Casablanca',
    emoji: '🏙️',
    description: 'Economic capital, Atlantic coast'
  },
  benimellal: {
    name: 'Beni Mellal',
    emoji: '⛰️',
    description: 'Agricultural region, Atlas foothills'
  },
  sale: {
    name: 'Salé',
    emoji: '🌊',
    description: 'Historic city, Atlantic coast'
  }
};

function CitySelector({ cities, selectedCity, onCityChange }) {
  const readyCities = cities.filter(c => c.status === 'ready');
  
  // If no cities loaded yet, use defaults
  const displayCities = readyCities.length > 0 
    ? readyCities 
    : Object.keys(CITY_INFO).map(city => ({ city, status: 'ready' }));

  return (
    <div className="city-selector glass-card">
      <h2>Select City</h2>
      <div className="city-buttons">
        {displayCities.map(({ city, status }) => {
          const info = CITY_INFO[city] || { name: city, emoji: '📍', description: '' };
          const isSelected = city === selectedCity;
          const isReady = status === 'ready';

          return (
            <button
              key={city}
              className={`city-btn ${isSelected ? 'selected' : ''} ${!isReady ? 'disabled' : ''}`}
              onClick={() => isReady && onCityChange(city)}
              disabled={!isReady}
            >
              <span className="city-emoji">{info.emoji}</span>
              <span className="city-name">{info.name}</span>
              <span className="city-description">{info.description}</span>
              {!isReady && <span className="city-status">Unavailable</span>}
            </button>
          );
        })}
      </div>
    </div>
  );
}

export default CitySelector;
