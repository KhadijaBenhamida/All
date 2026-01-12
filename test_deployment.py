#!/usr/bin/env python
"""
Docker Deployment Test Script
Tests all services in the Docker stack to ensure proper integration
"""
import requests
import time
import sys
from typing import Dict, Any, List

# Configuration
FRONTEND_URL = "http://localhost"
API_URL = "http://localhost:8000"
POSTGRES_CONNECTION = "postgresql://weather_user:changeme123@localhost:5432/weather_forecast"

# ANSI colors
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"


def print_header(text: str):
    """Print section header"""
    print(f"\n{BLUE}{'=' * 70}{RESET}")
    print(f"{BLUE}{text:^70}{RESET}")
    print(f"{BLUE}{'=' * 70}{RESET}\n")


def print_success(text: str):
    """Print success message"""
    print(f"{GREEN}✓{RESET} {text}")


def print_error(text: str):
    """Print error message"""
    print(f"{RED}✗{RESET} {text}")


def print_warning(text: str):
    """Print warning message"""
    print(f"{YELLOW}⚠{RESET} {text}")


def print_info(text: str):
    """Print info message"""
    print(f"{BLUE}ℹ{RESET} {text}")


def test_api_health() -> bool:
    """Test API health endpoint"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print_success(f"API is healthy: {data['status']}")
            print_info(f"  Available cities: {', '.join(data['available_cities'])}")
            print_info(f"  Model version: {data['model_version']}")
            return True
        else:
            print_error(f"API health check failed: HTTP {response.status_code}")
            return False
    except requests.RequestException as e:
        print_error(f"Cannot connect to API: {e}")
        return False


def test_api_cities() -> bool:
    """Test cities endpoint"""
    try:
        response = requests.get(f"{API_URL}/cities", timeout=10)
        if response.status_code == 200:
            data = response.json()
            cities = data['cities']
            print_success(f"Cities endpoint working: {len(cities)} cities")
            for city in cities:
                status_icon = "✓" if city['status'] == 'ready' else "✗"
                forecasts = city.get('forecasts', {}).get('total_forecasts', 0)
                events = city.get('events', {}).get('total_events', 0)
                print_info(f"  {status_icon} {city['city']}: {forecasts} forecasts, {events} events")
            return True
        else:
            print_error(f"Cities endpoint failed: HTTP {response.status_code}")
            return False
    except requests.RequestException as e:
        print_error(f"Cannot fetch cities: {e}")
        return False


def test_api_forecast(city: str = "casablanca") -> bool:
    """Test forecast generation"""
    try:
        print_info(f"Generating forecast for {city}...")
        response = requests.post(
            f"{API_URL}/forecast",
            json={"city_name": city, "include_events": True},
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            forecast_days = len(data['forecast'])
            total_events = data['events']['summary']['total_events']
            max_severity = data['events']['summary']['max_severity']
            
            print_success(f"Forecast generated: {forecast_days} days, {total_events} events")
            print_info(f"  Training days: {data['metadata']['total_days']}")
            print_info(f"  Model parameters: {data['metadata']['model_params']}")
            print_info(f"  Max severity: {max_severity}")
            
            # Show first day
            if forecast_days > 0:
                day1 = data['forecast'][0]
                print_info(f"  Day 1 ({day1['date']}): {day1['temperature_max']:.1f}°C / {day1['temperature_min']:.1f}°C, {day1['precipitation']:.1f}mm")
            
            return True
        else:
            print_error(f"Forecast failed: HTTP {response.status_code}")
            if response.text:
                print_error(f"  {response.text}")
            return False
            
    except requests.RequestException as e:
        print_error(f"Cannot generate forecast: {e}")
        return False


def test_api_stats() -> bool:
    """Test stats endpoint"""
    try:
        response = requests.get(f"{API_URL}/stats", timeout=10)
        if response.status_code == 200:
            data = response.json()
            api_stats = data['api']
            forecast_stats = data['forecasts']
            event_stats = data['events']
            
            print_success("Statistics endpoint working")
            print_info(f"  API: {api_stats['total_requests']} requests, {api_stats['avg_response_time_ms']:.0f}ms avg")
            print_info(f"  Forecasts: {forecast_stats['total_forecasts']} total")
            print_info(f"  Events: {event_stats['total_events']} total")
            return True
        else:
            print_error(f"Stats endpoint failed: HTTP {response.status_code}")
            return False
    except requests.RequestException as e:
        print_error(f"Cannot fetch stats: {e}")
        return False


def test_frontend() -> bool:
    """Test frontend is accessible"""
    try:
        response = requests.get(FRONTEND_URL, timeout=10)
        if response.status_code == 200:
            print_success("Frontend is accessible")
            if "Weather Forecast" in response.text or "<!DOCTYPE html>" in response.text:
                print_info("  HTML content detected")
            return True
        else:
            print_error(f"Frontend returned HTTP {response.status_code}")
            return False
    except requests.RequestException as e:
        print_error(f"Cannot connect to frontend: {e}")
        return False


def test_database() -> bool:
    """Test PostgreSQL connection"""
    try:
        import psycopg2
        conn = psycopg2.connect(POSTGRES_CONNECTION)
        cursor = conn.cursor()
        
        # Test connection
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        print_success(f"PostgreSQL connected")
        print_info(f"  {version.split(',')[0]}")
        
        # Check tables
        cursor.execute("""
            SELECT table_name FROM information_schema.tables 
            WHERE table_schema = 'public' 
            ORDER BY table_name;
        """)
        tables = [row[0] for row in cursor.fetchall()]
        print_info(f"  Tables: {', '.join(tables)}")
        
        # Check record counts
        for table in ['cities', 'forecasts', 'weather_events']:
            if table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table};")
                count = cursor.fetchone()[0]
                print_info(f"    {table}: {count} records")
        
        cursor.close()
        conn.close()
        return True
        
    except ImportError:
        print_warning("psycopg2 not installed, skipping database test")
        return True
    except Exception as e:
        print_error(f"Database connection failed: {e}")
        return False


def test_docker_services() -> bool:
    """Test Docker services are running"""
    try:
        import subprocess
        result = subprocess.run(
            ["docker", "ps", "--format", "{{.Names}}\t{{.Status}}"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            services = []
            for line in lines:
                if '\t' in line:
                    name, status = line.split('\t', 1)
                    if 'weather' in name.lower():
                        services.append((name, status))
            
            if services:
                print_success(f"Docker services running: {len(services)}")
                for name, status in services:
                    print_info(f"  {name}: {status}")
                return True
            else:
                print_warning("No weather services found in Docker")
                return False
        else:
            print_error("Docker command failed")
            return False
            
    except FileNotFoundError:
        print_warning("Docker not installed or not in PATH")
        return False
    except Exception as e:
        print_error(f"Cannot check Docker services: {e}")
        return False


def run_all_tests():
    """Run all tests and report results"""
    print_header("Weather Forecast System - Docker Deployment Test")
    
    results = {
        "Docker Services": test_docker_services(),
        "PostgreSQL Database": test_database(),
        "API Health": test_api_health(),
        "API Cities": test_api_cities(),
        "API Forecast": test_api_forecast("casablanca"),
        "API Statistics": test_api_stats(),
        "Frontend": test_frontend(),
    }
    
    # Summary
    print_header("Test Results Summary")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        if result:
            print_success(f"{test_name}")
        else:
            print_error(f"{test_name}")
    
    print(f"\n{BLUE}{'=' * 70}{RESET}")
    if passed == total:
        print(f"{GREEN}✓ All tests passed ({passed}/{total}){RESET}")
        print(f"{GREEN}  Deployment is fully functional!{RESET}")
        sys.exit(0)
    else:
        print(f"{YELLOW}⚠ {passed}/{total} tests passed{RESET}")
        print(f"{YELLOW}  Some services may need attention{RESET}")
        sys.exit(1)


if __name__ == "__main__":
    try:
        run_all_tests()
    except KeyboardInterrupt:
        print(f"\n{YELLOW}Tests interrupted by user{RESET}")
        sys.exit(1)
    except Exception as e:
        print(f"\n{RED}Test suite failed: {e}{RESET}")
        sys.exit(1)
