import React from 'react';
import './EventAlerts.css';

const SEVERITY_CONFIG = {
  EXTREME: {
    icon: '🔴',
    color: '#e74c3c',
    bgColor: '#fee',
    label: 'EXTREME ALERT'
  },
  HIGH: {
    icon: '🚨',
    color: '#e67e22',
    bgColor: '#ffd',
    label: 'HIGH ALERT'
  },
  MODERATE: {
    icon: '⚠️',
    color: '#f39c12',
    bgColor: '#ffc',
    label: 'MODERATE WARNING'
  },
  LOW: {
    icon: 'ℹ️',
    color: '#3498db',
    bgColor: '#eff',
    label: 'LOW WARNING'
  }
};

function EventAlerts({ events }) {
  if (!events || !events.detailed_events || events.detailed_events.length === 0) {
    return null;
  }

  const { summary, detailed_events } = events;
  const maxSeverity = summary.max_severity || 'LOW';
  const severityConfig = SEVERITY_CONFIG[maxSeverity] || SEVERITY_CONFIG.LOW;

  // Sort events by severity
  const sortedEvents = [...detailed_events].sort((a, b) => {
    const severityOrder = { EXTREME: 4, HIGH: 3, MODERATE: 2, LOW: 1 };
    return (severityOrder[b.severity] || 0) - (severityOrder[a.severity] || 0);
  });

  return (
    <div className="event-alerts glass-card" style={{ borderColor: severityConfig.color }}>
      <div className="alerts-header" style={{ borderBottomColor: severityConfig.color }}>
        <div className="alert-title">
          <span className="alert-icon">{severityConfig.icon}</span>
          <h2>Extreme Weather Events Detected</h2>
        </div>
        <div className="alert-summary">
          <div className="summary-stat">
            <span className="stat-number">{summary.total_events}</span>
            <span className="stat-label">Total Events</span>
          </div>
          <div className="summary-stat">
            <span className="stat-number" style={{ color: severityConfig.color }}>
              {summary.max_severity}
            </span>
            <span className="stat-label">Max Severity</span>
          </div>
          <div className="summary-stat">
            <span className="stat-number">{summary.severity_score}</span>
            <span className="stat-label">Risk Score</span>
          </div>
        </div>
      </div>

      <div className="event-types-summary">
        <strong>Event Types:</strong>
        {Object.entries(summary.event_types || {}).map(([type, count]) => (
          <span key={type} className="event-type-badge">
            {type} ({count})
          </span>
        ))}
      </div>

      {summary.high_risk_days && summary.high_risk_days.length > 0 && (
        <div className="high-risk-days">
          <strong>⚠️ High Risk Days:</strong> {summary.high_risk_days.join(', ')}
        </div>
      )}

      <div className="events-list">
        {sortedEvents.map((event) => {
          const config = SEVERITY_CONFIG[event.severity] || SEVERITY_CONFIG.LOW;
          
          return (
            <div 
              key={event.event_id} 
              className="event-card"
              style={{ 
                backgroundColor: config.bgColor,
                borderLeftColor: config.color
              }}
            >
              <div className="event-header">
                <span className="event-icon">{config.icon}</span>
                <div className="event-title-section">
                  <h3>{event.type}</h3>
                  <span 
                    className="event-severity"
                    style={{ backgroundColor: config.color }}
                  >
                    {event.severity}
                  </span>
                </div>
              </div>

              <div className="event-details">
                <p className="event-description">{event.description}</p>
                
                <div className="event-meta">
                  {event.date && (
                    <div className="meta-item">
                      <strong>📅 Date:</strong> {event.date}
                    </div>
                  )}
                  {event.start_date && event.end_date && (
                    <div className="meta-item">
                      <strong>📅 Period:</strong> {event.start_date} to {event.end_date}
                    </div>
                  )}
                  {event.duration_days && (
                    <div className="meta-item">
                      <strong>⏱️ Duration:</strong> {event.duration_days} days
                    </div>
                  )}
                  {event.category && (
                    <div className="meta-item">
                      <strong>🏷️ Category:</strong> {event.category}
                    </div>
                  )}
                  {event.confidence && (
                    <div className="meta-item">
                      <strong>📊 Confidence:</strong> {event.confidence}
                    </div>
                  )}
                </div>

                {event.recommendations && event.recommendations.length > 0 && (
                  <div className="event-recommendations">
                    <strong>💡 Recommendations:</strong>
                    <ul>
                      {event.recommendations.map((rec, idx) => (
                        <li key={idx}>{rec}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default EventAlerts;
