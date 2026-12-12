import numpy as np
import pytest

from gridmind.optimisation import optimise_battery_dispatch


def test_dispatch_respects_energy_and_battery_constraints():
    demand = np.array([20, 20, 20, 20], dtype=float)
    solar = np.array([0, 15, 15, 0], dtype=float)
    result = optimise_battery_dispatch(
        demand_kwh=demand,
        solar_kwh=solar,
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
    assert schedule["solar_curtailment_kwh"].ge(0).all()
    assert result.final_soc_kwh >= 15 - 1e-6
    assert np.isfinite(result.optimised_cost)

    # Check the energy balance for every hourly interval.
    lhs = (
        schedule["grid_import_kwh"]
        + schedule["discharge_kwh"]
        - schedule["charge_kwh"]
        - schedule["solar_curtailment_kwh"]
    )
    rhs = demand - solar
    np.testing.assert_allclose(lhs.to_numpy(), rhs, atol=1e-7)


def test_solar_surplus_can_be_curtailed_when_battery_is_full():
    result = optimise_battery_dispatch(
        demand_kwh=np.array([5.0, 5.0]),
        solar_kwh=np.array([30.0, 30.0]),
        tariff_r_per_kwh=np.array([2.0, 2.0]),
        capacity_kwh=20,
        max_power_kw=5,
        initial_soc_fraction=1.0,
    )
    assert result.schedule["solar_curtailment_kwh"].sum() > 0
    assert result.schedule["state_of_charge_kwh"].between(0, 20).all()


def test_invalid_inputs_are_rejected():
    with pytest.raises(ValueError):
        optimise_battery_dispatch(
            demand_kwh=np.array([-1.0]),
            solar_kwh=np.array([0.0]),
            tariff_r_per_kwh=np.array([1.0]),
        )
