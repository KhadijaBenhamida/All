-- Weather Forecasting Database Schema
-- PostgreSQL 16+

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login TIMESTAMP WITH TIME ZONE
);

-- Cities table
CREATE TABLE IF NOT EXISTS cities (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    country VARCHAR(100) DEFAULT 'Morocco',
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    timezone VARCHAR(50),
    model_status VARCHAR(20) DEFAULT 'ready',
    last_forecast_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Insert default cities
INSERT INTO cities (name, latitude, longitude, timezone, model_status) VALUES
    ('casablanca', 33.5731, -7.5898, 'Africa/Casablanca', 'ready'),
    ('benimellal', 32.3373, -6.3498, 'Africa/Casablanca', 'ready'),
    ('sale', 34.0531, -6.7985, 'Africa/Casablanca', 'ready')
ON CONFLICT (name) DO NOTHING;

-- Forecasts table
CREATE TABLE IF NOT EXISTS forecasts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    city_id INTEGER NOT NULL REFERENCES cities(id) ON DELETE CASCADE,
    forecast_date DATE NOT NULL,
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    model_version VARCHAR(50) DEFAULT 'WeatherLSTM-v1',
    horizon_days INTEGER DEFAULT 7,
    forecast_data JSONB NOT NULL,
    events_data JSONB,
    metadata JSONB
);

-- Weather events table
CREATE TABLE IF NOT EXISTS weather_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    forecast_id UUID REFERENCES forecasts(id) ON DELETE CASCADE,
    city_id INTEGER NOT NULL REFERENCES cities(id) ON DELETE CASCADE,
    event_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    confidence VARCHAR(20),
    start_date DATE NOT NULL,
    end_date DATE,
    duration_days INTEGER,
    description TEXT,
    recommendations TEXT[],
    event_data JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- API usage logs table
CREATE TABLE IF NOT EXISTS api_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    endpoint VARCHAR(255) NOT NULL,
    method VARCHAR(10) NOT NULL,
    status_code INTEGER,
    response_time_ms INTEGER,
    ip_address INET,
    user_agent TEXT,
    request_body JSONB,
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- User sessions table
CREATE TABLE IF NOT EXISTS user_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_accessed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_forecasts_city_date ON forecasts(city_id, forecast_date DESC);
CREATE INDEX IF NOT EXISTS idx_forecasts_generated_at ON forecasts(generated_at DESC);
CREATE INDEX IF NOT EXISTS idx_events_city_dates ON weather_events(city_id, start_date, end_date);
CREATE INDEX IF NOT EXISTS idx_events_severity ON weather_events(severity);
CREATE INDEX IF NOT EXISTS idx_api_logs_created_at ON api_logs(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_api_logs_user_id ON api_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON user_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_token ON user_sessions(token_hash);
CREATE INDEX IF NOT EXISTS idx_sessions_expires ON user_sessions(expires_at);

-- GIN indexes for JSONB columns
CREATE INDEX IF NOT EXISTS idx_forecasts_data_gin ON forecasts USING GIN (forecast_data);
CREATE INDEX IF NOT EXISTS idx_events_data_gin ON weather_events USING GIN (event_data);

-- Functions for automatic timestamp updates
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger for users table
CREATE TRIGGER update_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Function to clean old forecasts (keep last 30 days)
CREATE OR REPLACE FUNCTION clean_old_forecasts()
RETURNS void AS $$
BEGIN
    DELETE FROM forecasts
    WHERE generated_at < NOW() - INTERVAL '30 days';
END;
$$ LANGUAGE plpgsql;

-- Function to clean old API logs (keep last 90 days)
CREATE OR REPLACE FUNCTION clean_old_logs()
RETURNS void AS $$
BEGIN
    DELETE FROM api_logs
    WHERE created_at < NOW() - INTERVAL '90 days';
END;
$$ LANGUAGE plpgsql;

-- Function to clean expired sessions
CREATE OR REPLACE FUNCTION clean_expired_sessions()
RETURNS void AS $$
BEGIN
    DELETE FROM user_sessions
    WHERE expires_at < NOW();
END;
$$ LANGUAGE plpgsql;

-- Views for analytics
CREATE OR REPLACE VIEW forecast_stats AS
SELECT
    c.name AS city_name,
    COUNT(DISTINCT f.id) AS total_forecasts,
    COUNT(DISTINCT we.id) AS total_events,
    MAX(f.generated_at) AS last_forecast,
    AVG((f.metadata->>'total_days')::INTEGER) AS avg_training_days
FROM cities c
LEFT JOIN forecasts f ON c.id = f.city_id
LEFT JOIN weather_events we ON f.id = we.forecast_id
GROUP BY c.id, c.name;

CREATE OR REPLACE VIEW event_summary AS
SELECT
    c.name AS city_name,
    we.event_type,
    we.severity,
    COUNT(*) AS count,
    AVG(we.duration_days) AS avg_duration,
    MIN(we.start_date) AS first_occurrence,
    MAX(we.end_date) AS last_occurrence
FROM weather_events we
JOIN cities c ON we.city_id = c.id
GROUP BY c.name, we.event_type, we.severity
ORDER BY c.name, count DESC;

-- Grant permissions (adjust as needed)
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO weather_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO weather_user;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO weather_user;

-- Success message
DO $$
BEGIN
    RAISE NOTICE 'Database schema initialized successfully!';
    RAISE NOTICE 'Tables created: users, cities, forecasts, weather_events, api_logs, user_sessions';
    RAISE NOTICE 'Default cities inserted: casablanca, benimellal, sale';
END $$;
