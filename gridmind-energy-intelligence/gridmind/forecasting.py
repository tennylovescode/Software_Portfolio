"""Chronological demand forecasting and hold-out evaluation."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

from .data import make_forecasting_features

FEATURE_COLUMNS = [
    "hour", "day_of_week", "month", "temperature_c",
    "demand_lag_24", "demand_lag_168", "demand_mean_24",
]


@dataclass
class ForecastResult:
    model: RandomForestRegressor
    evaluation: pd.DataFrame
    mae: float
    rmse: float
    features: list[str]


def train_and_evaluate(data: pd.DataFrame, test_fraction: float = 0.2, seed: int = 42) -> ForecastResult:
    """Train on the earlier observations and evaluate on the latest observations."""
    if not 0.05 <= test_fraction <= 0.4:
        raise ValueError("test_fraction must be between 0.05 and 0.4")

    frame = make_forecasting_features(data)
    split = int(len(frame) * (1 - test_fraction))
    if split < 100 or len(frame) - split < 24:
        raise ValueError("Not enough observations for a reliable chronological split")

    train, test = frame.iloc[:split], frame.iloc[split:]
    model = RandomForestRegressor(
        n_estimators=180,
        min_samples_leaf=2,
        max_features=0.9,
        random_state=seed,
        n_jobs=-1,
    )
    model.fit(train[FEATURE_COLUMNS], train["demand_kwh"])
    predictions = model.predict(test[FEATURE_COLUMNS])

    evaluation = test[["timestamp", "demand_kwh"]].copy()
    evaluation["predicted_kwh"] = predictions
    evaluation["residual_kwh"] = evaluation["demand_kwh"] - evaluation["predicted_kwh"]

    mae = float(mean_absolute_error(evaluation["demand_kwh"], predictions))
    rmse = float(np.sqrt(mean_squared_error(evaluation["demand_kwh"], predictions)))
    return ForecastResult(model, evaluation.reset_index(drop=True), mae, rmse, FEATURE_COLUMNS)
