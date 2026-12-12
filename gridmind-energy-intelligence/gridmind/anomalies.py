"""Unsupervised anomaly detection for simulated energy observations."""

from __future__ import annotations

import pandas as pd
from sklearn.ensemble import IsolationForest


def detect_anomalies(data: pd.DataFrame, contamination: float = 0.02, seed: int = 42) -> pd.DataFrame:
    """Return a copy with anomaly labels and a continuous anomaly score.

    A label of -1 means the Isolation Forest considers the row unusual.
    It is a review signal, not proof of a fault or malicious activity.
    """
    if not 0.001 <= contamination <= 0.2:
        raise ValueError("contamination must be between 0.001 and 0.2")

    required = {"demand_kwh", "solar_kwh", "temperature_c", "timestamp"}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    frame = data.copy()
    hour = pd.to_datetime(frame["timestamp"]).dt.hour
    features = pd.DataFrame({
        "demand_kwh": frame["demand_kwh"],
        "solar_kwh": frame["solar_kwh"],
        "temperature_c": frame["temperature_c"],
        "hour": hour,
        "demand_change": frame["demand_kwh"].diff().fillna(0),
    }).replace([float("inf"), float("-inf")], 0).fillna(0)

    model = IsolationForest(
        n_estimators=160,
        contamination=contamination,
        random_state=seed,
    )
    labels = model.fit_predict(features)
    frame["anomaly_label"] = labels
    frame["anomaly_score"] = -model.decision_function(features)
    return frame
