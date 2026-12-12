"""Linear-programming battery dispatch under explicit physical constraints."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import linprog


@dataclass
class DispatchResult:
    schedule: pd.DataFrame
    baseline_cost: float
    optimised_cost: float
    savings: float
    final_soc_kwh: float


def optimise_battery_dispatch(
    demand_kwh: np.ndarray,
    solar_kwh: np.ndarray,
    tariff_r_per_kwh: np.ndarray,
    capacity_kwh: float = 120.0,
    max_power_kw: float = 35.0,
    initial_soc_fraction: float = 0.5,
    round_trip_efficiency: float = 0.9,
    throughput_cost: float = 0.015,
) -> DispatchResult:
    """Minimise import cost over an hourly horizon using scipy.optimize.linprog.

    Hourly intervals are assumed, so kW limits correspond numerically to kWh
    per interval. Solar surplus can be curtailed when the battery cannot
    absorb it; exports are not modelled.
    """
    demand = np.asarray(demand_kwh, dtype=float)
    solar = np.asarray(solar_kwh, dtype=float)
    tariff = np.asarray(tariff_r_per_kwh, dtype=float)

    if demand.ndim != 1 or len(demand) == 0 or demand.shape != solar.shape or demand.shape != tariff.shape:
        raise ValueError("demand, solar and tariff must be non-empty one-dimensional arrays of equal length")
    if not all(np.isfinite(a).all() for a in (demand, solar, tariff)):
        raise ValueError("Inputs must contain only finite values")
    if (demand < 0).any() or (solar < 0).any() or (tariff <= 0).any():
        raise ValueError("Demand and solar must be non-negative; tariffs must be positive")
    if capacity_kwh <= 0 or max_power_kw <= 0:
        raise ValueError("Battery capacity and power must be positive")
    if not 0 <= initial_soc_fraction <= 1:
        raise ValueError("initial_soc_fraction must be between 0 and 1")
    if not 0 < round_trip_efficiency <= 1:
        raise ValueError("round_trip_efficiency must be in (0, 1]")

    periods = len(demand)
    initial_soc = capacity_kwh * initial_soc_fraction
    eta_charge = np.sqrt(round_trip_efficiency)
    eta_discharge = np.sqrt(round_trip_efficiency)

    # Variable order: grid imports, charge, discharge, SOC, solar curtailment.
    n = 5 * periods
    grid_idx = np.arange(0, periods)
    charge_idx = np.arange(periods, 2 * periods)
    discharge_idx = np.arange(2 * periods, 3 * periods)
    soc_idx = np.arange(3 * periods, 4 * periods)
    curtail_idx = np.arange(4 * periods, 5 * periods)

    objective = np.zeros(n)
    objective[grid_idx] = tariff
    objective[charge_idx] = throughput_cost
    objective[discharge_idx] = throughput_cost
    objective[curtail_idx] = 0.0001

    a_eq = np.zeros((2 * periods, n))
    b_eq = np.zeros(2 * periods)
    for t in range(periods):
        # Grid + discharge - charge - curtailment = demand - solar.
        a_eq[t, grid_idx[t]] = 1
        a_eq[t, charge_idx[t]] = -1
        a_eq[t, discharge_idx[t]] = 1
        a_eq[t, curtail_idx[t]] = -1
        b_eq[t] = demand[t] - solar[t]

        # SOC[t] = SOC[t-1] + eta_c*charge - discharge/eta_d.
        a_eq[periods + t, soc_idx[t]] = 1
        a_eq[periods + t, charge_idx[t]] = -eta_charge
        a_eq[periods + t, discharge_idx[t]] = 1 / eta_discharge
        if t == 0:
            b_eq[periods + t] = initial_soc
        else:
            a_eq[periods + t, soc_idx[t - 1]] = -1

    # End the horizon with at least the starting charge level.
    a_ub = np.zeros((1, n))
    a_ub[0, soc_idx[-1]] = -1
    b_ub = np.array([-initial_soc])

    bounds = (
        [(0, None)] * periods
        + [(0, max_power_kw)] * periods
        + [(0, max_power_kw)] * periods
        + [(0, capacity_kwh)] * periods
        + [(0, None)] * periods
    )

    result = linprog(
        objective,
        A_ub=a_ub,
        b_ub=b_ub,
        A_eq=a_eq,
        b_eq=b_eq,
        bounds=bounds,
        method="highs",
    )
    if not result.success:
        raise RuntimeError(f"Battery optimisation failed: {result.message}")

    grid = result.x[grid_idx]
    charge = result.x[charge_idx]
    discharge = result.x[discharge_idx]
    soc = result.x[soc_idx]
    curtailment = result.x[curtail_idx]
    net_load = np.maximum(demand - solar, 0)
    baseline_cost = float(np.dot(net_load, tariff))
    optimised_cost = float(np.dot(grid, tariff))

    schedule = pd.DataFrame({
        "hour": np.arange(periods),
        "demand_kwh": demand,
        "solar_kwh": solar,
        "grid_import_kwh": grid,
        "charge_kwh": charge,
        "discharge_kwh": discharge,
        "solar_curtailment_kwh": curtailment,
        "state_of_charge_kwh": soc,
        "tariff_r_per_kwh": tariff,
    })
    return DispatchResult(
        schedule=schedule,
        baseline_cost=baseline_cost,
        optimised_cost=optimised_cost,
        savings=baseline_cost - optimised_cost,
        final_soc_kwh=float(soc[-1]),
    )
