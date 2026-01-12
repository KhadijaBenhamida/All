import torch
from datetime import timedelta, datetime, timezone
from model.knoweldge_system.helpers import (
    load_model, load_weather_data, inverse_scale_predictions, 
    build_last_sequence, validate_weather_data, validate_predictions,
    TARGET_COLS, TARGET_UNITS, HORIZON, LOOKBACK
)
from model.knoweldge_system.predict_extreme import integrate_events_into_forecast
import joblib
import argparse
import json

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

def run_forecast(artifact_path):
    """Run LSTM weather forecast with extreme event detection.
    
    Args:
        artifact_path: Path to model artifacts directory
        
    Returns:
        Dictionary with forecast, metadata, and extreme events
    """
    try:
        # ---- Load artifacts
        feature_bundle = joblib.load(f"{artifact_path}/feature_scaler_bundle.pkl")
        feature_scaler = feature_bundle["scaler"]
        feature_cols = feature_bundle["feature_cols"]
        target_scalers = joblib.load(f"{artifact_path}/target_scalers.pkl")

        model = load_model(input_size=len(feature_cols), model_path=f"{artifact_path}/best_lstm_model.pt")
        
        df = load_weather_data(f"{artifact_path}/weather.csv")
        
        # ---- Validate input data
        validate_weather_data(df)

        # ---- Build input
        X_last = build_last_sequence(
            df,
            feature_cols,
            feature_scaler,
            LOOKBACK
        )
        X_last = X_last.to(DEVICE)

        # ---- Predict
        with torch.no_grad():
            Y_scaled = model(X_last).cpu().numpy()

        Y_real = inverse_scale_predictions(Y_scaled, target_scalers)
        # Data is already laid out as [day1_allvars, day2_allvars, ...day7_allvars]
        Y_real = Y_real.reshape(HORIZON, len(TARGET_COLS))

        # ---- Build dates
        start_date = df.index.max() + timedelta(days=1)
        forecast_dates = [
            start_date + timedelta(days=i)
            for i in range(HORIZON)
        ]
        
        # ---- Validate predictions
        validate_predictions(Y_real, forecast_dates)

        # ---- Build forecast JSON
        forecast = []
        for i, date in enumerate(forecast_dates):
            day = {
                "date": date.strftime("%Y-%m-%d")
            }
            for j, var in enumerate(TARGET_COLS):
                day[var] = {
                    "value": round(float(Y_real[i, j]), 2),
                    "unit": TARGET_UNITS[var]
                }
            forecast.append(day)

        result = {
            "metadata": {
                "model": "WeatherLSTM",
                "horizon_days": HORIZON,
                "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                "location_data_range": {
                    "start": df.index[0].strftime("%Y-%m-%d"),
                    "end": df.index[-1].strftime("%Y-%m-%d"),
                    "total_days": len(df)
                },
                "forecast_period": {
                    "start": forecast_dates[0].strftime("%Y-%m-%d"),
                    "end": forecast_dates[-1].strftime("%Y-%m-%d")
                }
            },
            "forecast": forecast,
            "events": {}
        }
        
        # ---- Detect and integrate extreme events
        result = integrate_events_into_forecast(result)
        
        return result
        
    except Exception as e:
        import traceback
        return {
            "error": True,
            "message": str(e),
            "type": type(e).__name__,
            "traceback": traceback.format_exc()
        }


# CLI Interface
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Run LSTM weather forecast with extreme event detection"
    )
    parser.add_argument(
        "--artifact-path",
        required=True,
        help="Path to model artifacts directory (contains model, scalers, and weather data)"
    )
    parser.add_argument(
        "--output",
        choices=["json", "pretty", "summary"],
        default="pretty",
        help="Output format: json (raw JSON), pretty (formatted), summary (events only)"
    )
    
    args = parser.parse_args()
    
    result = run_forecast(args.artifact_path)
    
    if args.output == "json":
        print(json.dumps(result, indent=2))
    elif args.output == "summary":
        if result.get("error"):
            print(f"ERROR: {result['message']}")
        else:
            events_summary = result.get("events", {}).get("summary", {})
            print(f"\n{'='*60}")
            print(f"EXTREME EVENTS SUMMARY")
            print(f"{'='*60}")
            print(f"Total Events: {events_summary.get('total_events', 0)}")
            print(f"Severity Score: {events_summary.get('severity_score', 0)}")
            print(f"Max Severity: {events_summary.get('max_severity', 'NONE')}")
            print(f"\nEvent Types:")
            for etype, count in events_summary.get('event_types', {}).items():
                print(f"  - {etype}: {count}")
            print(f"\nHigh Risk Days: {', '.join(events_summary.get('high_risk_days', [])) or 'None'}")
    else:  # pretty
        if result.get("error"):
            print(f"ERROR: {result['message']}")
        else:
            print(f"\n{'='*60}")
            print(f"WEATHER FORECAST - {result['metadata']['horizon_days']}-Day Outlook")
            print(f"{'='*60}")
            print(f"Generated: {result['metadata']['generated_at']}")
            print(f"Period: {result['metadata']['forecast_period']['start']} to {result['metadata']['forecast_period']['end']}")
            print(f"\n{'-'*60}")
            
            for day in result['forecast']:
                print(f"\n📅 {day['date']}")
                print(f"  🌡️  Temp: {day['mean_temperature']['value']}°C (min: {day['min_temperature']['value']}°C, max: {day['max_temperature']['value']}°C)")
                print(f"  🌧️  Precipitation: {day['total_precipitation']['value']} mm")
                print(f"  💨 Wind: {day['mean_windSpeed']['value']} m/s")
                print(f"  👁️  Visibility: {day['mean_visibility']['value']} km")
            
            events_summary = result.get("events", {}).get("summary", {})
            if events_summary.get('total_events', 0) > 0:
                print(f"\n{'-'*60}")
                print(f"⚠️  EXTREME EVENTS DETECTED: {events_summary['total_events']}")
                print(f"{'-'*60}")
                
                for event in result["events"]["detailed_events"]:
                    severity_icon = {"LOW": "ℹ️", "MODERATE": "⚠️", "HIGH": "🚨", "EXTREME": "🔴"}.get(event["severity"], "")
                    print(f"\n{severity_icon} {event['type']} [{event['severity']}]")
                    print(f"   {event['description']}")
                    if "recommendations" in event:
                        print(f"   Recommendations:")
                        for rec in event["recommendations"]:
                            print(f"     • {rec}")
            else:
                print(f"\n{'-'*60}")
                print(f"✅ No extreme weather events detected")
            
            print(f"\n{'='*60}\n")
