"""
CRUD operations for Weather Forecasting System
Database service layer with SQLAlchemy
"""
from sqlalchemy.orm import Session
from sqlalchemy import desc, func, and_
from typing import List, Optional, Dict, Any
from datetime import datetime, date, timedelta
import uuid

from .database import User, City, Forecast, WeatherEvent, APILog, UserSession


# ==================== City CRUD ====================

def get_city(db: Session, city_id: int) -> Optional[City]:
    """Get city by ID"""
    return db.query(City).filter(City.id == city_id).first()


def get_city_by_name(db: Session, name: str) -> Optional[City]:
    """Get city by name (case-insensitive)"""
    return db.query(City).filter(func.lower(City.name) == name.lower()).first()


def get_cities(db: Session, skip: int = 0, limit: int = 100) -> List[City]:
    """Get all cities with pagination"""
    return db.query(City).offset(skip).limit(limit).all()


def create_city(db: Session, name: str, latitude: float = None, longitude: float = None, 
                country: str = "Morocco", timezone: str = None) -> City:
    """Create new city"""
    city = City(
        name=name.lower(),
        country=country,
        latitude=latitude,
        longitude=longitude,
        timezone=timezone
    )
    db.add(city)
    db.commit()
    db.refresh(city)
    return city


def update_city_forecast_time(db: Session, city_id: int) -> None:
    """Update last forecast timestamp for city"""
    city = get_city(db, city_id)
    if city:
        city.last_forecast_at = datetime.utcnow()
        db.commit()


# ==================== Forecast CRUD ====================

def create_forecast(db: Session, city_id: int, forecast_date: date,
                   forecast_data: Dict[str, Any], events_data: Dict[str, Any] = None,
                   metadata: Dict[str, Any] = None, model_version: str = "WeatherLSTM-v1",
                   horizon_days: int = 7) -> Forecast:
    """Create new forecast record"""
    forecast = Forecast(
        city_id=city_id,
        forecast_date=forecast_date,
        model_version=model_version,
        horizon_days=horizon_days,
        forecast_data=forecast_data,
        events_data=events_data,
        forecast_metadata=metadata  # Use forecast_metadata attribute
    )
    db.add(forecast)
    db.commit()
    db.refresh(forecast)
    
    # Update city's last forecast time
    update_city_forecast_time(db, city_id)
    
    return forecast


def get_forecast(db: Session, forecast_id: uuid.UUID) -> Optional[Forecast]:
    """Get forecast by ID"""
    return db.query(Forecast).filter(Forecast.id == forecast_id).first()


def get_latest_forecast(db: Session, city_id: int) -> Optional[Forecast]:
    """Get most recent forecast for a city"""
    return db.query(Forecast).filter(
        Forecast.city_id == city_id
    ).order_by(desc(Forecast.generated_at)).first()


def get_forecasts_by_city(db: Session, city_id: int, skip: int = 0, limit: int = 10) -> List[Forecast]:
    """Get forecasts for a city with pagination"""
    return db.query(Forecast).filter(
        Forecast.city_id == city_id
    ).order_by(desc(Forecast.generated_at)).offset(skip).limit(limit).all()


def get_forecasts_by_date_range(db: Session, city_id: int, start_date: date, end_date: date) -> List[Forecast]:
    """Get forecasts within date range"""
    return db.query(Forecast).filter(
        and_(
            Forecast.city_id == city_id,
            Forecast.forecast_date >= start_date,
            Forecast.forecast_date <= end_date
        )
    ).order_by(desc(Forecast.forecast_date)).all()


def delete_old_forecasts(db: Session, days: int = 30) -> int:
    """Delete forecasts older than specified days"""
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    count = db.query(Forecast).filter(Forecast.generated_at < cutoff_date).delete()
    db.commit()
    return count


# ==================== Weather Event CRUD ====================

def create_weather_event(db: Session, forecast_id: uuid.UUID, city_id: int,
                        event_type: str, severity: str, start_date: date,
                        end_date: date = None, duration_days: int = None,
                        description: str = None, recommendations: List[str] = None,
                        confidence: str = None, event_data: Dict[str, Any] = None) -> WeatherEvent:
    """Create weather event record"""
    event = WeatherEvent(
        forecast_id=forecast_id,
        city_id=city_id,
        event_type=event_type,
        severity=severity,
        start_date=start_date,
        end_date=end_date,
        duration_days=duration_days,
        description=description,
        recommendations=recommendations,
        confidence=confidence,
        event_data=event_data
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def get_events_by_forecast(db: Session, forecast_id: uuid.UUID) -> List[WeatherEvent]:
    """Get all events for a forecast"""
    return db.query(WeatherEvent).filter(WeatherEvent.forecast_id == forecast_id).all()


def get_events_by_city(db: Session, city_id: int, skip: int = 0, limit: int = 100) -> List[WeatherEvent]:
    """Get events for a city"""
    return db.query(WeatherEvent).filter(
        WeatherEvent.city_id == city_id
    ).order_by(desc(WeatherEvent.created_at)).offset(skip).limit(limit).all()


def get_events_by_severity(db: Session, city_id: int, severity: str) -> List[WeatherEvent]:
    """Get events filtered by severity level"""
    return db.query(WeatherEvent).filter(
        and_(
            WeatherEvent.city_id == city_id,
            WeatherEvent.severity == severity
        )
    ).order_by(desc(WeatherEvent.start_date)).all()


def get_upcoming_events(db: Session, city_id: int, days_ahead: int = 7) -> List[WeatherEvent]:
    """Get events starting within next N days"""
    today = date.today()
    future_date = today + timedelta(days=days_ahead)
    
    return db.query(WeatherEvent).filter(
        and_(
            WeatherEvent.city_id == city_id,
            WeatherEvent.start_date >= today,
            WeatherEvent.start_date <= future_date
        )
    ).order_by(WeatherEvent.start_date).all()


# ==================== API Log CRUD ====================

def create_api_log(db: Session, endpoint: str, method: str, status_code: int = None,
                  response_time_ms: int = None, ip_address: str = None,
                  user_agent: str = None, request_body: Dict[str, Any] = None,
                  error_message: str = None, user_id: uuid.UUID = None) -> APILog:
    """Create API request log"""
    log = APILog(
        user_id=user_id,
        endpoint=endpoint,
        method=method,
        status_code=status_code,
        response_time_ms=response_time_ms,
        ip_address=ip_address,
        user_agent=user_agent,
        request_body=request_body,
        error_message=error_message
    )
    db.add(log)
    db.commit()
    return log


def get_api_logs(db: Session, skip: int = 0, limit: int = 100) -> List[APILog]:
    """Get API logs with pagination"""
    return db.query(APILog).order_by(desc(APILog.created_at)).offset(skip).limit(limit).all()


def get_error_logs(db: Session, hours: int = 24) -> List[APILog]:
    """Get error logs from last N hours"""
    cutoff_time = datetime.utcnow() - timedelta(hours=hours)
    return db.query(APILog).filter(
        and_(
            APILog.created_at >= cutoff_time,
            APILog.status_code >= 400
        )
    ).order_by(desc(APILog.created_at)).all()


def delete_old_logs(db: Session, days: int = 90) -> int:
    """Delete logs older than specified days"""
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    count = db.query(APILog).filter(APILog.created_at < cutoff_date).delete()
    db.commit()
    return count


# ==================== Statistics ====================

def get_forecast_stats(db: Session, city_id: int = None) -> Dict[str, Any]:
    """Get forecast statistics"""
    query = db.query(
        func.count(Forecast.id).label("total_forecasts"),
        func.max(Forecast.generated_at).label("last_forecast")
    )
    
    if city_id:
        query = query.filter(Forecast.city_id == city_id)
    
    result = query.first()
    
    return {
        "total_forecasts": result.total_forecasts if result else 0,
        "last_forecast": result.last_forecast.isoformat() if result and result.last_forecast else None
    }


def get_event_stats(db: Session, city_id: int = None) -> Dict[str, Any]:
    """Get event statistics by severity"""
    query = db.query(
        WeatherEvent.severity,
        func.count(WeatherEvent.id).label("count")
    )
    
    if city_id:
        query = query.filter(WeatherEvent.city_id == city_id)
    
    query = query.group_by(WeatherEvent.severity)
    
    results = query.all()
    
    stats = {
        "total_events": sum(r.count for r in results),
        "by_severity": {r.severity: r.count for r in results}
    }
    
    return stats


def get_api_stats(db: Session, hours: int = 24) -> Dict[str, Any]:
    """Get API usage statistics"""
    cutoff_time = datetime.utcnow() - timedelta(hours=hours)
    
    query = db.query(
        func.count(APILog.id).label("total_requests"),
        func.avg(APILog.response_time_ms).label("avg_response_time"),
        func.count(func.nullif(APILog.status_code >= 400, False)).label("error_count")
    ).filter(APILog.created_at >= cutoff_time)
    
    result = query.first()
    
    return {
        "total_requests": result.total_requests if result else 0,
        "avg_response_time_ms": round(result.avg_response_time, 2) if result and result.avg_response_time else 0,
        "error_count": result.error_count if result else 0,
        "error_rate": round((result.error_count / result.total_requests * 100), 2) if result and result.total_requests > 0 else 0
    }


# ==================== User CRUD (Authentication) ====================

def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """Get user by username"""
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get user by email"""
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, username: str, hashed_password: str, email: str = None) -> User:
    """Create new user with hashed password"""
    user = User(
        username=username,
        email=email,
        hashed_password=hashed_password,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user_last_login(db: Session, user_id: int) -> None:
    """Update user's last login timestamp"""
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.last_login = datetime.utcnow()
        db.commit()
