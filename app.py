"""Streamlit interface for the underground mine VoD research prototype.

This interface runs the existing per-fan energy scenario model. It is not a
mine-wide ventilation network solver, safety system, or control interface.
"""
from __future__ import annotations

import csv
import io
import math
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

MODEL_DIR = Path(__file__).resolve().parent / "vod_v2"
sys.path.insert(0, str(MODEL_DIR))

from fan_performance import FanCurve  # noqa: E402
from vod_model import Fan, Finance, Tariff, evaluate  # noqa: E402

st.set_page_config(page_title="VoD Optimisation Engine", page_icon="⛏️", layout="wide")

st.title("Underground Mine Ventilation-on-Demand")
st.caption("Research prototype · Fan energy and tariff scenario screening")

st.warning(
    "Engineering boundary: this version models individual fans using the existing "
    "fan-curve/system-resistance approximation or the illustrative efficiency curve. "
    "It does not solve a connected mine ventilation network, verify statutory airflow, "
    "model gas/dust, or control equipment. All example values are illustrative."
)

def load_curve(upload, fan_id: str) -> FanCurve:
    """Build one FanCurve from a SITE_DATA_TEMPLATE-compatible CSV upload."""
    text = upload.getvalue().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    required = {
        "fan_id", "airflow_m3_s", "static_pressure_pa",
        "measured_electrical_kw", "fan_speed_rpm",
    }
    missing = required - set(reader.fieldnames or [])
    if missing:
        raise ValueError("CSV missing columns: " + ", ".join(sorted(missing)))
    rows = []
    for row in reader:
        if (row.get("fan_id") or "").strip() == fan_id:
            rows.append((
                float(row["airflow_m3_s"]),
                float(row["static_pressure_pa"]),
                float(row["measured_electrical_kw"]),
                float(row["fan_speed_rpm"]),
            ))
    if len(rows) < 2:
        raise ValueError(f"CSV needs at least two points for fan_id '{fan_id}'.")
    speeds = [row[3] for row in rows]
    reference_speed = sum(speeds) / len(speeds)
    if max(abs(speed - reference_speed) for speed in speeds) > 1.0:
        raise ValueError("Selected points must be measured at one common speed (±1 rpm).")
    points = tuple(sorted(
        ((q, pressure, kw) for q, pressure, kw, _ in rows),
        key=lambda point: point[0],
    ))
    return FanCurve(points=points, reference_speed_rpm=reference_speed)

with st.sidebar:
    st.header("Scenario setup")
    fan_count = st.number_input("Number of fans", min_value=1, max_value=20, value=6, step=1)
    st.caption("Start with synthetic values. Replace them only with authorised, verified data.")
    st.divider()
    st.subheader("Electricity tariff (BWP)")
    peak_rate = st.number_input("Peak rate · BWP/kWh", min_value=0.0, value=2.24, step=0.05)
    standard_rate = st.number_input("Standard rate · BWP/kWh", min_value=0.0, value=1.60, step=0.05)
    offpeak_rate = st.number_input("Off-peak rate · BWP/kWh", min_value=0.0, value=1.15, step=0.05)
    peak_hours = st.multiselect("Peak hours", list(range(24)), default=[7, 8, 9, 18, 19, 20])
    offpeak_hours = st.multiselect("Off-peak hours", list(range(24)), default=[0, 1, 2, 3, 4, 5, 22, 23])
    demand_rate = st.number_input("Demand charge · BWP/kVA/month", min_value=0.0, value=0.0, step=10.0)
    st.divider()
    st.subheader("Financial assumptions")
    capex = st.number_input("Capital cost · BWP", min_value=0.0, value=850000.0, step=10000.0)
    maintenance = st.number_input("Annual maintenance · BWP", min_value=0.0, value=45000.0, step=1000.0)
    discount = st.number_input("Discount rate", min_value=0.0, max_value=0.99, value=0.12, step=0.01)
    life = st.number_input("Project life · years", min_value=1, max_value=30, value=5)
    days = st.number_input("Operating days/year", min_value=0, max_value=366, value=365)

fans = []
st.subheader("Fan configuration")
st.write("Set the requested reduced-flow period and the minimum airflow fraction approved for the scenario.")
columns = st.columns(2)
for index in range(int(fan_count)):
    with columns[index % 2]:
        with st.expander(f"Fan {index + 1}", expanded=(index == 0)):
            name = st.text_input("Fan identifier", value=f"F{index + 1}", key=f"name_{index}")
            rated_kw = st.number_input("Rated electrical input · kW", min_value=0.1, value=75.0, step=1.0, key=f"kw_{index}")
            min_flow = st.slider("Minimum required flow fraction", 0.10, 1.00, 0.45, 0.05, key=f"min_{index}")
            low_flow = st.slider("Requested reduced-flow fraction", float(min_flow), 1.00, max(float(min_flow), 0.45), 0.05, key=f"low_{index}")
            start_hour = st.number_input("Reduced-flow start hour", 0, 23, 0, key=f"start_{index}")
            end_hour = st.number_input("Reduced-flow end hour (exclusive)", 1, 24, 6, key=f"end_{index}")
            uploaded_curve = st.file_uploader(
                "Optional measured fan-curve CSV", type=["csv"], key=f"curve_{index}",
                help="Use the repository's SITE_DATA_TEMPLATE-compatible columns and matching fan_id.",
            )
            resistance = None
            curve = None
            if uploaded_curve is not None:
                csv_fan_id = st.text_input("fan_id in uploaded CSV", value=name, key=f"csvid_{index}")
                resistance = st.number_input(
                    "Quadratic system resistance K · Pa/(m³/s)²",
                    min_value=0.000001, value=200.0, format="%.6f", key=f"k_{index}",
                )
                try:
                    curve = load_curve(uploaded_curve, csv_fan_id)
                    st.success(f"Loaded {len(curve.points)} points at {curve.reference_speed_rpm:.1f} rpm.")
                except (ValueError, UnicodeDecodeError) as exc:
                    st.error(str(exc))
                    st.stop()
            fans.append(Fan(
                name=name, rated_electrical_kw=float(rated_kw),
                low_flow_ratio=float(low_flow),
                minimum_required_flow_ratio=float(min_flow),
                low_start_hour=int(start_hour), low_end_hour=int(end_hour),
                fan_curve=curve,
                system_resistance_pa_s2_per_m6=resistance,
            ))

st.subheader("Operating constraints")
forced_hours = st.multiselect(
    "Hours when the model must hold full flow",
    list(range(24)), default=[],
    help="Use this only for an approved scenario assumption. It does not establish a safety requirement.",
)

if st.button("Run VoD scenario", type="primary", use_container_width=True):
    try:
        tariff = Tariff(
            peak_bwp_per_kwh=float(peak_rate),
            standard_bwp_per_kwh=float(standard_rate),
            off_peak_bwp_per_kwh=float(offpeak_rate),
            peak_hours=tuple(sorted(peak_hours)),
            off_peak_hours=tuple(sorted(offpeak_hours)),
            demand_bwp_per_kva_month=float(demand_rate),
        )
        finance = Finance(
            capex_bwp=float(capex),
            annual_maintenance_bwp=float(maintenance),
            discount_rate=float(discount),
            project_life_years=int(life),
            operating_days_per_year=int(days),
        )
        result = evaluate(fans=fans, tariff=tariff, finance=finance,
                          forced_full_flow_hours=forced_hours)
    except (ValueError, ZeroDivisionError) as exc:
        st.error(f"Scenario could not be evaluated: {exc}")
        st.stop()

    st.success("Scenario calculation completed.")
    st.caption("Results are model outputs based on the inputs above—not measured mine savings or an operating recommendation.")

    payback = result["simple_payback_months"]
    metrics = st.columns(4)
    metrics[0].metric("Daily energy saving", f"BWP {result['daily_energy_saving_bwp']:,.2f}")
    metrics[1].metric("Energy reduction", f"{result['energy_reduction_fraction']:.1%}")
    metrics[2].metric("Simple payback", f"{payback:.1f} months" if math.isfinite(payback) else "Not achieved")
    metrics[3].metric("Project NPV", f"BWP {result['npv_bwp']:,.0f}")

    left, right = st.columns(2)
    with left:
        st.subheader("Daily energy")
        st.bar_chart(pd.DataFrame({
            "Baseline (kWh)": [result["baseline_kwh_day"]],
            "Scheduled (kWh)": [result["scheduled_kwh_day"]],
        }).T.rename(columns={0: "kWh"}))
        st.metric("Baseline daily cost", f"BWP {result['baseline_energy_cost_bwp_day']:,.2f}")
        st.metric("Scheduled daily cost", f"BWP {result['scheduled_energy_cost_bwp_day']:,.2f}")
    with right:
        st.subheader("Hourly electrical demand")
        hourly = pd.DataFrame({
            "Hour": list(range(24)),
            "Baseline kW": result["baseline_kw"],
            "Scheduled kW": result["scheduled_kw"],
        }).set_index("Hour")
        st.line_chart(hourly)

    st.subheader("Fan-level operating profile")
    flow_data = pd.DataFrame(result["hourly_flow_ratio"])
    flow_data.index.name = "Hour"
    st.line_chart(flow_data)
    fan_power = pd.DataFrame(result["hourly_fan_electrical_kw"])
    fan_power.index.name = "Hour"
    with st.expander("Hourly fan electrical input (kW)"):
        st.line_chart(fan_power)

    summary = pd.DataFrame([
        {"Measure": "Baseline energy", "Value": f"{result['baseline_kwh_day']:,.2f} kWh/day"},
        {"Measure": "Scheduled energy", "Value": f"{result['scheduled_kwh_day']:,.2f} kWh/day"},
        {"Measure": "Daily energy-cost saving", "Value": f"BWP {result['daily_energy_saving_bwp']:,.2f}"},
        {"Measure": "Baseline peak demand", "Value": f"{result['baseline_peak_kva']:,.2f} kVA"},
        {"Measure": "Scheduled peak demand", "Value": f"{result['scheduled_peak_kva']:,.2f} kVA"},
        {"Measure": "Monthly demand-charge saving", "Value": f"BWP {result['monthly_demand_saving_bwp']:,.2f}"},
        {"Measure": "Year-1 net cash flow", "Value": f"BWP {result['annual_net_cashflow_bwp_year1']:,.2f}"},
        {"Measure": "NPV", "Value": f"BWP {result['npv_bwp']:,.2f}"},
    ])
    st.subheader("Financial and energy summary")
    st.dataframe(summary, hide_index=True, use_container_width=True)
    st.download_button(
        "Download scenario summary (CSV)",
        data=summary.to_csv(index=False).encode("utf-8"),
        file_name="vod_scenario_summary.csv",
        mime="text/csv",
    )
    with st.expander("Model warnings and assumptions"):
        for warning in result["warnings"]:
            st.write(f"- {warning}")
        st.write("Fan power method by fan:")
        st.json(result["fan_power_method"])

st.divider()
st.caption(
    "Research prototype only. Do not use this interface to set ventilation controls, "
    "approve re-entry, or override mine procedures. Use authorised data and competent "
    "ventilation-engineering review."
)
