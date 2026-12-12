"""Streamlit dashboard for the GridMind energy intelligence prototype."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from gridmind.anomalies import detect_anomalies
from gridmind.data import generate_energy_data
from gridmind.forecasting import train_and_evaluate
from gridmind.optimisation import optimise_battery_dispatch

st.set_page_config(page_title="GridMind | Energy Intelligence", page_icon="⚡", layout="wide")

st.title("⚡ GridMind")
st.caption("Energy forecasting · anomaly detection · battery optimisation")
st.info(
    "Portfolio prototype using simulated hourly data. It is not connected to a live grid "
    "or meter, and its recommendations must not be used to control real equipment."
)

with st.sidebar:
    st.header("Scenario controls")
    days = st.slider("Simulation period (days)", 30, 180, 120, step=15)
    inject = st.toggle("Inject synthetic demand anomalies", value=True)
    st.divider()
    st.subheader("Battery configuration")
    capacity = st.slider("Capacity (kWh)", 40, 300, 120, step=10)
    power = st.slider("Maximum power (kW)", 10, 100, 35, step=5)
    initial_soc = st.slider("Initial state of charge", 0.0, 1.0, 0.5, step=0.05)
    efficiency = st.slider("Round-trip efficiency", 0.70, 1.00, 0.90, step=0.01)
    contamination = st.slider("Anomaly sensitivity", 0.005, 0.08, 0.02, step=0.005)


@st.cache_data(show_spinner=False)
def load_data(number_of_days: int, anomalies: bool) -> pd.DataFrame:
    return generate_energy_data(days=number_of_days, seed=42, inject_anomalies=anomalies)


data = load_data(days, inject)
with st.spinner("Training forecasting model and analysing the simulated energy profile..."):
    forecast = train_and_evaluate(data)
    flagged = detect_anomalies(data, contamination=contamination)

evaluation = forecast.evaluation
last_day = evaluation.tail(24).copy()
aligned = data.set_index("timestamp").reindex(last_day["timestamp"])
dispatch = optimise_battery_dispatch(
    demand_kwh=last_day["predicted_kwh"].to_numpy(),
    solar_kwh=aligned["solar_kwh"].to_numpy(),
    tariff_r_per_kwh=aligned["tariff_r_per_kwh"].to_numpy(),
    capacity_kwh=float(capacity),
    max_power_kw=float(power),
    initial_soc_fraction=float(initial_soc),
    round_trip_efficiency=float(efficiency),
)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Forecast MAE", f"{forecast.mae:.2f} kWh")
m2.metric("Forecast RMSE", f"{forecast.rmse:.2f} kWh")
m3.metric("Anomalies flagged", f"{int((flagged['anomaly_label'] == -1).sum())}")
m4.metric(
    "Simulated daily cost change",
    f"R{dispatch.savings:,.2f}",
    help="Baseline import cost minus optimised import cost for the selected 24-hour hold-out horizon.",
)

tab1, tab2, tab3, tab4 = st.tabs(
    ["Energy overview", "Forecast evaluation", "Anomaly monitor", "Battery optimiser"]
)

with tab1:
    st.subheader("Simulated demand and solar generation")
    chart_data = data.tail(24 * 7).melt(
        id_vars="timestamp",
        value_vars=["demand_kwh", "solar_kwh"],
        var_name="series",
        value_name="energy_kwh",
    )
    fig = px.line(
        chart_data,
        x="timestamp",
        y="energy_kwh",
        color="series",
        title="Latest seven simulated days",
        labels={"energy_kwh": "Energy (kWh)", "timestamp": "Time"},
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Demand and generation are generated from documented synthetic patterns; they are not live measurements.")

with tab2:
    st.subheader("Chronological hold-out forecast")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=evaluation["timestamp"], y=evaluation["demand_kwh"], name="Observed demand"))
    fig.add_trace(go.Scatter(x=evaluation["timestamp"], y=evaluation["predicted_kwh"], name="Model forecast"))
    fig.update_layout(title="Observed vs predicted demand", xaxis_title="Time", yaxis_title="Energy (kWh)")
    st.plotly_chart(fig, use_container_width=True)
    training_rows = len(data) - 168 - len(evaluation)
    st.write(f"Training observations: **{training_rows:,}** · Hold-out observations: **{len(evaluation):,}**")
    st.caption("This is a one-step-ahead evaluation using previously observed lag values.")
    st.dataframe(evaluation.tail(48), use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Unusual energy observations")
    anomalies = flagged.loc[flagged["anomaly_label"] == -1].sort_values("anomaly_score", ascending=False)
    recent = flagged.tail(24 * 14)
    fig = px.scatter(
        recent,
        x="timestamp",
        y="demand_kwh",
        color=recent["anomaly_label"].astype(str),
        title="Isolation Forest flags (last 14 days)",
        labels={"demand_kwh": "Demand (kWh)", "timestamp": "Time", "color": "Model label"},
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption("A flag indicates an observation the model considers unusual. Investigate before drawing operational conclusions.")
    st.dataframe(
        anomalies[["timestamp", "demand_kwh", "solar_kwh", "temperature_c", "anomaly_score"]].head(30),
        use_container_width=True,
        hide_index=True,
    )

with tab4:
    st.subheader("24-hour battery dispatch plan")
    schedule = dispatch.schedule
    fig = go.Figure()
    fig.add_trace(go.Bar(x=schedule["hour"], y=schedule["grid_import_kwh"], name="Grid import"))
    fig.add_trace(go.Bar(x=schedule["hour"], y=schedule["charge_kwh"], name="Battery charge"))
    fig.add_trace(go.Bar(x=schedule["hour"], y=schedule["discharge_kwh"], name="Battery discharge"))
    fig.add_trace(go.Bar(x=schedule["hour"], y=schedule["solar_curtailment_kwh"], name="Solar curtailed"))
    fig.update_layout(
        barmode="group",
        title="Optimised energy flows",
        xaxis_title="Hour in planning horizon",
        yaxis_title="Energy (kWh)",
    )
    st.plotly_chart(fig, use_container_width=True)
    left, right = st.columns(2)
    left.metric("Baseline import cost", f"R{dispatch.baseline_cost:,.2f}")
    right.metric("Optimised import cost", f"R{dispatch.optimised_cost:,.2f}")
    st.line_chart(schedule.set_index("hour")["state_of_charge_kwh"])
    st.caption("State of charge (kWh)")
    st.dataframe(schedule.round(3), use_container_width=True, hide_index=True)
    st.download_button(
        "Download dispatch schedule (CSV)",
        data=schedule.to_csv(index=False).encode("utf-8"),
        file_name="gridmind_dispatch_schedule.csv",
        mime="text/csv",
    )

st.divider()
st.caption("Built as a scientific-computing and machine-learning portfolio project. All scenario outputs are simulated.")
