"""Tests for LSTM model and helpers."""
import pytest
import numpy as np
from pathlib import Path


def test_target_cols_definition():
    """Test that TARGET_COLS is defined correctly."""
    from model.knoweldge_system.helpers import TARGET_COLS
    
    assert len(TARGET_COLS) == 7
    assert "mean_temperature" in TARGET_COLS
    assert "max_temperature" in TARGET_COLS
    assert "min_temperature" in TARGET_COLS
    assert "total_precipitation" in TARGET_COLS


def test_horizon_constant():
    """Test HORIZON constant value."""
    from model.knoweldge_system.helpers import HORIZON
    
    assert HORIZON == 7


def test_lookback_constant():
    """Test LOOKBACK constant value."""
    from model.knoweldge_system.helpers import LOOKBACK
    
    assert LOOKBACK == 14


def test_inverse_scale_predictions_non_negative():
    """Test that inverse_scale_predictions clips negative values."""
    from model.knoweldge_system.helpers import inverse_scale_predictions, TARGET_COLS, HORIZON
    
    # Create dummy scalers (identity transform for testing)
    class DummyScaler:
        def inverse_transform(self, X):
            return X  # Return as-is
    
    target_scalers = {col: DummyScaler() for col in TARGET_COLS}
    
    # Create predictions with some negative values
    num_vars = len(TARGET_COLS)
    Y_scaled = np.random.randn(1, HORIZON * num_vars)
    
    # Make some values negative
    Y_scaled[0, :5] = -10  # First few values negative
    
    # Inverse scale
    Y_real = inverse_scale_predictions(Y_scaled, target_scalers)
    
    # Reshape to check by variable
    Y_temp = Y_real.reshape(HORIZON, num_vars)
    
    # Check that wind speed and visibility are non-negative
    wind_idx = TARGET_COLS.index("mean_windSpeed")
    visibility_idx = TARGET_COLS.index("mean_visibility")
    precip_idx = TARGET_COLS.index("total_precipitation")
    
    assert np.all(Y_temp[:, wind_idx] >= 0), "Wind speed should be non-negative"
    assert np.all(Y_temp[:, visibility_idx] >= 0), "Visibility should be non-negative"
    assert np.all(Y_temp[:, precip_idx] >= 0), "Precipitation should be non-negative"


def test_inverse_scale_predictions_bounds():
    """Test that inverse_scale_predictions respects physical bounds."""
    from model.knoweldge_system.helpers import inverse_scale_predictions, TARGET_COLS, HORIZON
    
    class DummyScaler:
        def inverse_transform(self, X):
            return X * 100  # Amplify to test bounds
    
    target_scalers = {col: DummyScaler() for col in TARGET_COLS}
    
    # Create very large values
    num_vars = len(TARGET_COLS)
    Y_scaled = np.ones((1, HORIZON * num_vars)) * 10
    
    # Inverse scale
    Y_real = inverse_scale_predictions(Y_scaled, target_scalers)
    
    # Reshape to check by variable
    Y_temp = Y_real.reshape(HORIZON, num_vars)
    
    # Check bounds
    wind_idx = TARGET_COLS.index("mean_windSpeed")
    visibility_idx = TARGET_COLS.index("mean_visibility")
    
    assert np.all(Y_temp[:, wind_idx] <= 50), "Wind speed should be <= 50 m/s"
    assert np.all(Y_temp[:, visibility_idx] <= 50), "Visibility should be <= 50 km"


def test_lstm_model_structure():
    """Test LSTM model can be instantiated."""
    from model.knoweldge_system.helpers import WeatherLSTM, FEATURE_COLS, TARGET_COLS
    
    model = WeatherLSTM(
        input_size=len(FEATURE_COLS),
        hidden_size=64,
        output_size=len(TARGET_COLS) * 7,
        num_layers=2,
        dropout=0.2
    )
    
    assert model is not None
    assert model.hidden_size == 64
    assert model.num_layers == 2


@pytest.mark.integration
def test_run_forecast_casablanca():
    """Test forecast generation for Casablanca (integration test)."""
    from model.knoweldge_system.run_forecast import run_forecast
    
    artifact_path = "model/knoweldge_system/artifacts/casablanca"
    
    if not Path(artifact_path).exists():
        pytest.skip("Artifacts not available")
    
    result = run_forecast(artifact_path)
    
    # Check structure
    assert "metadata" in result
    assert "forecast" in result
    assert "events" in result
    
    # Check forecast length
    assert len(result["forecast"]) == 7
    
    # Check each day has required fields
    for day in result["forecast"]:
        assert "date" in day
        assert "mean_temperature" in day
        assert "total_precipitation" in day
        assert day["total_precipitation"]["value"] >= 0


def test_validate_weather_data():
    """Test weather data validation function."""
    from model.knoweldge_system.helpers import validate_weather_data, FEATURE_COLS
    import pandas as pd
    
    # Create valid dataframe
    valid_df = pd.DataFrame({
        col: np.random.rand(100) for col in FEATURE_COLS
    })
    
    # Should not raise
    validate_weather_data(valid_df)
    
    # Test with insufficient rows
    small_df = valid_df.head(5)
    with pytest.raises(ValueError):
        validate_weather_data(small_df, min_rows=20)


def test_feature_cols_count():
    """Test that we have 14 feature columns."""
    from model.knoweldge_system.helpers import FEATURE_COLS
    
    assert len(FEATURE_COLS) == 14
