import React, { useState, useEffect, useRef } from 'react';
import './LivePredictions.css';

const LivePredictions = () => {
  const [predictions, setPredictions] = useState([]);
  const [connected, setConnected] = useState(false);
  const [messageCount, setMessageCount] = useState(0);
  const wsRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);

  // Severity colors
  const getSeverityColor = (label) => {
    const colors = {
      'MINIMAL': '#10b981', // green
      'LOW': '#fbbf24',     // yellow
      'MODERATE': '#f97316', // orange
      'HIGH': '#ef4444',     // red
      'EXTREME': '#a855f7',  // purple
    };
    return colors[label] || '#6b7280';
  };

  // Severity icon
  const getSeverityIcon = (label) => {
    const icons = {
      'MINIMAL': '🟢',
      'LOW': '🟡',
      'MODERATE': '🟠',
      'HIGH': '🔴',
      'EXTREME': '🟣',
    };
    return icons[label] || '⚪';
  };

  // Connect to WebSocket
  const connect = () => {
    try {
      const ws = new WebSocket('ws://localhost:8081/ws/predictions');
      
      ws.onopen = () => {
        console.log('✓ WebSocket connected');
        setConnected(true);
        
        // Send ping every 30 seconds to keep alive
        const pingInterval = setInterval(() => {
          if (ws.readyState === WebSocket.OPEN) {
            ws.send('ping');
          }
        }, 30000);
        
        ws.pingInterval = pingInterval;
      };

      ws.onmessage = (event) => {
        const message = JSON.parse(event.data);
        
        if (message.type === 'prediction') {
          setMessageCount((count) => count + 1);
          setPredictions((prev) => [message.data, ...prev].slice(0, 20)); // Keep last 20
        } else if (message.type === 'connected') {
          console.log('✓ Server confirmed connection:', message.message);
        }
      };

      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
      };

      ws.onclose = () => {
        console.log('✗ WebSocket disconnected');
        setConnected(false);
        
        // Clear ping interval
        if (ws.pingInterval) {
          clearInterval(ws.pingInterval);
        }
        
        // Attempt reconnection after 5 seconds
        reconnectTimeoutRef.current = setTimeout(() => {
          console.log('⟳ Attempting to reconnect...');
          connect();
        }, 5000);
      };

      wsRef.current = ws;
    } catch (error) {
      console.error('Failed to connect:', error);
    }
  };

  // Initialize connection on mount
  useEffect(() => {
    connect();

    // Cleanup on unmount
    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (wsRef.current) {
        if (wsRef.current.pingInterval) {
          clearInterval(wsRef.current.pingInterval);
        }
        wsRef.current.close();
      }
    };
  }, []);

  // Format timestamp
  const formatTime = (isoString) => {
    if (!isoString) return 'N/A';
    const date = new Date(isoString);
    return date.toLocaleTimeString();
  };

  return (
    <div className="live-predictions-container">
      <div className="live-header">
        <h2>
          <span className={`status-indicator ${connected ? 'connected' : 'disconnected'}`}>
            {connected ? '🔴' : '⚫'}
          </span>
          Live Weather Predictions
        </h2>
        <div className="live-stats">
          <span className="stat">
            <strong>Status:</strong> {connected ? 'Connected' : 'Disconnected'}
          </span>
          <span className="stat">
            <strong>Messages:</strong> {messageCount}
          </span>
          <span className="stat">
            <strong>Latest:</strong> {predictions.length > 0 ? formatTime(predictions[0].processed_at) : 'None'}
          </span>
        </div>
      </div>

      {!connected && (
        <div className="connection-warning">
          ⚠️ Disconnected from streaming server. Attempting to reconnect...
        </div>
      )}

      <div className="predictions-stream">
        {predictions.length === 0 && connected && (
          <div className="no-predictions">
            <p>⏳ Waiting for predictions...</p>
            <p className="hint">Make sure the Kafka producer and consumer are running</p>
          </div>
        )}

        {predictions.map((prediction, index) => {
          const fuzzy = prediction.fuzzy_assessment || {};
          const source = prediction.source_data || {};
          
          return (
            <div key={`${prediction.city}-${prediction.processed_at}-${index}`} className="prediction-card">
              <div className="card-header">
                <h3>
                  {getSeverityIcon(fuzzy.severity_label)} {prediction.city}
                </h3>
                <span className="timestamp">{formatTime(prediction.processed_at)}</span>
              </div>

              <div className="severity-badge" style={{ backgroundColor: getSeverityColor(fuzzy.severity_label) }}>
                <span className="severity-label">{fuzzy.severity_label || 'UNKNOWN'}</span>
                <span className="severity-score">{fuzzy.severity_score?.toFixed(1) || '0'}/100</span>
              </div>

              <div className="weather-data">
                <div className="data-item">
                  <span className="label">🌡️ Temperature:</span>
                  <span className="value">{source.temperature?.toFixed(1) || 'N/A'}°C</span>
                </div>
                <div className="data-item">
                  <span className="label">💨 Wind Speed:</span>
                  <span className="value">{source.wind_speed?.toFixed(1) || 'N/A'} m/s</span>
                </div>
                <div className="data-item">
                  <span className="label">🌧️ Precipitation:</span>
                  <span className="value">{source.precipitation?.toFixed(1) || 'N/A'} mm</span>
                </div>
                <div className="data-item">
                  <span className="label">💧 Humidity:</span>
                  <span className="value">{source.humidity || 'N/A'}%</span>
                </div>
              </div>

              {fuzzy.description && (
                <div className="fuzzy-description">
                  <p>{fuzzy.description}</p>
                </div>
              )}

              <div className="card-footer">
                <span className="latency">
                  ⏱️ Latency: {
                    prediction.processed_at && prediction.ingested_at
                      ? `${((new Date(prediction.processed_at) - new Date(prediction.ingested_at)) / 1000).toFixed(1)}s`
                      : 'N/A'
                  }
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default LivePredictions;
