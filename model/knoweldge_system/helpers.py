import pandas as pd
import torch
import torch
import torch.nn as nn
import numpy as np
import warnings
from pathlib import Path
from sklearn.exceptions import InconsistentVersionWarning
warnings.filterwarnings("ignore", category=InconsistentVersionWarning)

LOOKBACK = 14
HORIZON = 7

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

TARGET_COLS = [
    "mean_temperature",
    "max_temperature",
    "min_temperature",
    "total_precipitation",
    "mean_windSpeed",
    "mean_dewPoint",
    "mean_visibility",
]

TARGET_UNITS = {
    "mean_temperature": "°C",
    "max_temperature": "°C",
    "min_temperature": "°C",
    "total_precipitation": "mm",
    "mean_windSpeed": "m/s",
    "mean_dewPoint": "°C",
    "mean_visibility": "km",
}

class WeatherLSTM(nn.Module):
    def __init__(
        self,
        input_size,
        hidden_size=64,
        num_layers=2,
        horizon=7,
        num_targets=7,
        dropout=0.2
    ):
        super().__init__()

        self.horizon = horizon
        self.num_targets = num_targets
        self.output_size = horizon * num_targets

        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0
        )

        self.fc = nn.Linear(hidden_size, self.output_size)

    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        last_step = lstm_out[:, -1, :]
        out = self.fc(last_step)
        return out


# LOAD MODEL
def load_model(input_size: int, model_path):  
    model = WeatherLSTM(
        input_size=input_size,
        horizon=HORIZON,
        num_targets=len(TARGET_COLS),
    )
    model.load_state_dict(torch.load(model_path, map_location=DEVICE))
    model.to(DEVICE)
    model.eval()
    return model


# LOAD DATA
def load_weather_data(path):
    df = df = pd.read_csv(
        path,
        index_col=0,
        parse_dates=True
    )

    # Case 1: DATE column exists
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"])
        df = df.set_index("date")

    # Case 2: already indexed, but as string
    else:
        df.index = pd.to_datetime(df.index)

    df = df.sort_index()
    return df


# FEATURE ENGINEERING
def apply_feature_engineering(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df.sort_index()

    # --------------------
    # Temporal features
    # --------------------
    df["dow"] = df.index.dayofweek
    df["dow_sin"] = np.sin(2 * np.pi * df["dow"] / 7)
    df["dow_cos"] = np.cos(2 * np.pi * df["dow"] / 7)

    df["doy"] = df.index.dayofyear
    df["doy_sin"] = np.sin(2 * np.pi * df["doy"] / 365)
    df["doy_cos"] = np.cos(2 * np.pi * df["doy"] / 365)

    # --------------------
    # Lag features
    # --------------------
    for lag in [1, 3, 7]:
        df[f"mean_temperature_lag_{lag}"] = df["mean_temperature"].shift(lag)

    # --------------------
    # Rolling features
    # --------------------
    for w in [3, 7]:
        df[f"mean_temperature_roll_mean_{w}"] = (
            df["mean_temperature"]
            .rolling(w, min_periods=1)
            .mean()
        )

        df[f"total_precipitation_roll_sum_{w}"] = (
            df["total_precipitation"]
            .rolling(w, min_periods=1)
            .sum()
        )

    # --------------------
    # Change features
    # --------------------
    df["delta_temp_1d"] = df["mean_temperature"].diff(1)
    df["delta_temp_3d"] = df["mean_temperature"].diff(3)
    df["wind_increase_1d"] = df["mean_windSpeed"].diff(1)
    df["precip_increase_1d"] = df["total_precipitation"].diff(1)

    return df


# BUILD LAST INPUT SEQUENCE
def build_last_sequence(df, feature_cols, feature_scaler, lookback):
    df_fe = apply_feature_engineering(df)

    # take last LOOKBACK rows AFTER feature engineering
    X = df_fe.iloc[-lookback:][feature_cols]

    # safety check
    if X.isna().any().any():
        raise ValueError(
            "NaNs detected in inference window. "
            "Not enough historical data."
        )

    X_scaled = feature_scaler.transform(X.values)

    return torch.tensor(
        X_scaled, dtype=torch.float32
    ).unsqueeze(0)


# INVERSE SCALE OUTPUT
def inverse_scale_predictions(Y_scaled, target_scalers):
    """Inverse scale predictions from model output.
    
    Model outputs shape (1, HORIZON * len(TARGET_COLS)) laid out as:
    [day1_var1, day1_var2, ..., day1_var7, day2_var1, day2_var2, ..., day7_var7]
    
    Scalers were fit with shape (num_samples, HORIZON) for each variable.
    """
    Y_real = Y_scaled.copy()
    num_vars = len(TARGET_COLS)
    
    # Reshape to (HORIZON, num_vars) to access by variable
    Y_temp = Y_real.reshape(HORIZON, num_vars)
    
    for i, var in enumerate(TARGET_COLS):
        # Extract this variable for all days (column i)
        # Need to reshape to (1, HORIZON) for the scaler which expects (n_samples, HORIZON)
        var_values = Y_temp[:, i].reshape(1, -1)  # Shape (1, HORIZON)
        
        # Inverse scale
        var_scaled = target_scalers[var].inverse_transform(var_values)  # Returns (1, HORIZON)
        
        # Apply physical constraints (clip to realistic ranges)
        if var == "total_precipitation":
            var_scaled = np.maximum(0, var_scaled)  # Precipitation must be non-negative
        elif var == "mean_windSpeed":
            var_scaled = np.clip(var_scaled, 0, 50)  # Wind speed: 0-50 m/s (0-180 km/h)
        elif var == "mean_visibility":
            var_scaled = np.clip(var_scaled, 0, 50)  # Visibility: 0-50 km
        
        # Put back - flatten to column
        Y_temp[:, i] = var_scaled.flatten()
    
    # Flatten back to (1, HORIZON * num_vars)
    Y_real = Y_temp.reshape(1, -1)
    
    return Y_real


# VALIDATION: Check data quality
def validate_weather_data(df, min_rows=LOOKBACK):
    """Validate weather data meets minimum requirements."""
    if len(df) < min_rows:
        raise ValueError(
            f"Insufficient data: {len(df)} rows, need at least {min_rows}"
        )
    
    required_cols = TARGET_COLS + ["mean_windSpeed"]
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    
    # Check for excessive NaNs
    nan_pct = df[required_cols].isna().sum() / len(df)
    if (nan_pct > 0.1).any():
        problematic = nan_pct[nan_pct > 0.1].index.tolist()
        raise ValueError(
            f"Too many NaNs (>10%) in columns: {problematic}"
        )
    
    return True


# VALIDATION: Check prediction quality
def validate_predictions(Y_real, dates):
    """Validate predictions are physically reasonable."""
    issues = []
    
    # Check temperature ranges (Morocco climate)
    temp_idx = TARGET_COLS.index("mean_temperature")
    temps = Y_real[:, temp_idx*HORIZON:(temp_idx+1)*HORIZON].ravel()
    if np.any(temps < -10) or np.any(temps > 55):
        issues.append(f"Temperature out of range: {temps.min():.1f} to {temps.max():.1f}°C")
    
    # Check precipitation (should be non-negative after clipping)
    precip_idx = TARGET_COLS.index("total_precipitation")
    precip = Y_real[:, precip_idx*HORIZON:(precip_idx+1)*HORIZON].ravel()
    if np.any(precip < 0):
        issues.append(f"Negative precipitation detected: {precip.min():.2f}mm")
    
    if issues:
        warnings.warn(f"Prediction validation warnings: {'; '.join(issues)}")
    
    return len(issues) == 0