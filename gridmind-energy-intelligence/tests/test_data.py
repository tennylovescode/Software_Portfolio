import pandas as pd

from gridmind.data import generate_energy_data, make_forecasting_features
from gridmind.forecasting import train_and_evaluate
from gridmind.anomalies import detect_anomalies


def test_generator_is_reproducible_and_hourly():
    first = generate_energy_data(days=21, seed=7)
    second = generate_energy_data(days=21, seed=7)
    pd.testing.assert_frame_equal(first, second)
    assert len(first) == 21 * 24
    assert first["demand_kwh"].ge(0).all()
    assert first["solar_kwh"].ge(0).all()


def test_feature_engineering_drops_lag_warmup():
    data = generate_energy_data(days=21)
    features = make_forecasting_features(data)
    assert "demand_lag_168" in features
    assert features["demand_lag_168"].notna().all()


def test_forecast_uses_chronological_holdout():
    result = train_and_evaluate(generate_energy_data(days=30))
    assert result.mae > 0
    assert result.rmse >= result.mae * 0.5
    assert result.evaluation["timestamp"].is_monotonic_increasing


def test_anomaly_detector_adds_labels_and_scores():
    result = detect_anomalies(generate_energy_data(days=21))
    assert set(result["anomaly_label"].unique()).issubset({-1, 1})
    assert result["anomaly_score"].notna().all()
