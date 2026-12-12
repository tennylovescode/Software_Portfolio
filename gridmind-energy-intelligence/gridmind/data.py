"""Synthetic but reproducible hourly energy data for the GridMind demo."""

from __future__ import annotations

import numpy as np
import pandas as pd


def generate_energy_data(days: int = 120, seed: int = 42, inject_anomalies: bool = False) -> pd.DataFrame:
    """Generate hourly building demand, rooftop solar, temperature and tariffs.

    The data are simulated for demonstration and are not measurements from a
    real building or electricity network.
    """
    if days < 14:
        raise ValueError("days must be at least 14 to support weekly lag features")

    rng = np.random.default_rng(seed)
    timestamps = pd.date_range("2025-01-01", periods=days * 24, freq="h")
    hour = timestamps.hour.to_numpy()
    day_of_week = timestamps.dayofweek.to_numpy()
    day_index = np.arange(len(timestamps)) / 24.0

    daily_temperature = 22 + 7 * np.sin(2 * np.pi * (day_index - 35) / 365)
    temperature = daily_temperature + 4 * np.sin(2 * np.pi * (hour - 8) / 24)
    temperature += rng.normal(0, 1.3, len(timestamps))

    occupancy = np.where((hour >= 7) & (hour <= 19), 1.0, 0.55)
    weekday_factor = np.where(day_of_week < 5, 1.0, 0.82)
    morning_peak = 10 * np.exp(-0.5 * ((hour - 8) / 2.0) ** 2)
    evening_peak = 13 * np.exp(-0.5 * ((hour - 18) / 2.5) ** 2)
    cooling_load = np.maximum(temperature - 23, 0) * 1.15
    demand = 38 * occupancy * weekday_factor + morning_peak + evening_peak + cooling_load
    demand += 5 + rng.normal(0, 2.2, len(timestamps))
    demand = np.maximum(demand, 8)

    daylight = np.maximum(0, np.sin(np.pi * (hour - 6) / 12))
    seasonal = 0.82 + 0.18 * np.sin(2 * np.pi * (day_index - 80) / 365)
    solar = 32 * daylight * seasonal + rng.normal(0, 0.8, len(timestamps))
    solar = np.maximum(solar, 0)

    tariff = np.select(
        [((hour >= 7) & (hour < 10)) | ((hour >= 18) & (hour < 21)),
         (hour >= 10) & (hour < 18)],
        [3.20, 2.05],
        default=1.35,
    ).astype(float)

    if inject_anomalies:
        candidate = np.arange(48, len(timestamps) - 1)
        chosen = rng.choice(candidate, size=max(3, len(candidate) // 250), replace=False)
        demand[chosen] *= rng.uniform(1.8, 2.5, len(chosen))

    return pd.DataFrame({
        "timestamp": timestamps,
        "demand_kwh": demand.round(3),
        "solar_kwh": solar.round(3),
        "temperature_c": temperature.round(2),
        "tariff_r_per_kwh": tariff,
    })


def make_forecasting_features(data: pd.DataFrame) -> pd.DataFrame:
    """Create leakage-conscious calendar, weather and lag features."""
    required = {"timestamp", "demand_kwh", "temperature_c"}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    frame = data.copy()
    timestamp = pd.to_datetime(frame["timestamp"])
    frame["hour"] = timestamp.dt.hour
    frame["day_of_week"] = timestamp.dt.dayofweek
    frame["month"] = timestamp.dt.month
    frame["demand_lag_24"] = frame["demand_kwh"].shift(24)
    frame["demand_lag_168"] = frame["demand_kwh"].shift(168)
    frame["demand_mean_24"] = frame["demand_kwh"].shift(1).rolling(24).mean()
    return frame.dropna().reset_index(drop=True)
