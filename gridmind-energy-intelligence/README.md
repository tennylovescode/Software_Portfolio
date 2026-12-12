# GridMind — Energy Forecasting & Battery Optimisation

GridMind is an interactive energy-intelligence prototype that combines time-series machine learning, anomaly detection and constrained battery dispatch optimisation. It is designed around a simulated small commercial building with rooftop solar and battery storage.

> **Scope:** This is a research/portfolio prototype using reproducible synthetic data. It is not connected to a live electricity meter, utility grid or operational control system. Forecasts and savings are simulation results, not guarantees.

## Why this project

GridMind demonstrates how data science and physical system constraints can work together. It does not stop at predicting numbers: it uses a forecast in an optimisation model with explicit battery capacity, power, efficiency and solar-curtailment constraints.

## Features

- **Reproducible data simulator:** hourly demand, solar generation, temperature and time-of-use tariffs.
- **Demand forecasting:** Random Forest regression with lagged demand and calendar/weather features; chronological hold-out evaluation using MAE and RMSE.
- **Anomaly detection:** Isolation Forest flags unusual demand/solar/temperature observations and exposes an anomaly score.
- **Battery dispatch optimisation:** SciPy linear programming minimises simulated grid-energy cost subject to energy balance, charge/discharge power, state-of-charge, efficiency and solar-curtailment constraints.
- **Interactive dashboard:** Streamlit charts for the data, model performance, detected anomalies and battery schedule.
- **Automated tests and CI:** pytest checks data generation, feature engineering, forecasting and optimisation constraints.

## Architecture

```mermaid
flowchart TD
    A["Synthetic hourly energy data"] --> B["Feature engineering"]
    B --> C["Random Forest demand forecast"]
    A --> D["Isolation Forest anomaly monitor"]
    C --> E["24-hour planning horizon"]
    E --> F["Linear programming battery optimiser"]
    F --> G["Dispatch schedule and cost comparison"]
    C --> H["Streamlit dashboard"]
    D --> H
    G --> H
```

## Quick start

Python 3.10+ is recommended.

```bash
git clone https://github.com/tennylovescode/Software_Portfolio.git
cd Software_Portfolio/gridmind-energy-intelligence
python -m venv .venv
source .venv/bin/activate           # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit.

## Run tests

```bash
pip install -e ".[dev]"
pytest
```

## How the models work

### Forecasting

The simulator creates hourly observations. Features include hour, day of week, month, temperature, demand 24 hours ago, demand 168 hours ago and the previous 24-hour mean. The final chronological 20% is held out for evaluation; it is not randomly shuffled. The evaluation is one-step-ahead: lag features use previously observed demand values. MAE and RMSE are reported in kWh.

### Anomaly detection

Isolation Forest is fitted to demand, solar generation, temperature, hour and demand change. The dashboard reports flagged observations and an anomaly score. An anomaly flag is a model output requiring investigation, not proof of equipment failure or energy theft.

### Battery optimisation

For each hour, the linear programme chooses grid imports, battery charging, battery discharging, state of charge and solar curtailment. It minimises tariff-weighted imports plus a small throughput penalty, subject to:

- Energy balance: grid import + battery discharge − battery charge − solar curtailment = demand − solar generation.
- State-of-charge dynamics with separate charging and discharging efficiencies.
- Battery energy capacity and charge/discharge power limits.
- A terminal state-of-charge constraint that prevents the optimiser from simply emptying the battery at the end of the horizon.

The model assumes no export revenue, no demand charge and no battery degradation model beyond a simple throughput penalty. These are explicit simplifications. The baseline comparison assumes unused solar can be curtailed and does not earn export revenue.

## Configuration

The dashboard lets you change battery capacity, maximum charge/discharge power, initial state of charge and round-trip efficiency. The simulator also supports optional synthetic anomaly injection.

## Project structure

```text
gridmind-energy-intelligence/
├── app.py
├── gridmind/
│   ├── __init__.py
│   ├── data.py
│   ├── forecasting.py
│   ├── anomalies.py
│   └── optimisation.py
├── tests/
│   ├── test_data.py
│   └── test_optimisation.py
├── pyproject.toml
├── requirements.txt
└── Dockerfile
```

GitHub Actions runs the GridMind test suite from the repository-level `.github/workflows/gridmind-tests.yml` workflow.

## Responsible interpretation

All data are synthetic. Forecast quality depends on the simulated patterns and should not be interpreted as evidence of performance on real utility data. Before any real deployment, the system would need validated meter data, robust time-series backtesting, tariff verification, safety controls and human review.

## Author

Tiyiso Thuketana — Mathematics & Physics student interested in data science, machine learning and software engineering.
