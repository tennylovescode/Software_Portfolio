import numpy as np
import pytest

from gridmind.optimisation import optimise_battery_dispatch


def test_dispatch_respects_energy_and_battery_constraints():
    result = optimise_battery_dispatch(
        demand_kwh=np.array([20, 20, 20, 20], dtype=float),
        solar_kwh=np.array([0, 15, 15, 0], dtype=float),
        tariff_r_per_kwh=np.array([1, 3, 3, 1], dtype=float),
        capacity_kwh=30,
        max_power_kw=10,
        initial_soc_fraction=0.5,
    )
    schedule = result.schedule
    assert schedule["state_of_charge_kwh"].between(0, 30).all()
    assert schedule["charge_kwh"].between(0, 10).all()
    assert schedule["discharge_kwh"].between(0, 10).all()
    assert (schedule["grid_import_kwh"] >= -1e-8).all()
    assert result.final_soc_kwh >= 15 - 1e-6
    assert np.isfinite(result.optimised_cost)


def test_invalid_inputs_are_rejected():
    with pytest.raises(ValueError):
        optimise_battery_dispatch(
            demand_kwh=np.array([-1.0]),
            solar_kwh=np.array([0.0]),
            tariff_r_per_kwh=np.array([1.0]),
        )
