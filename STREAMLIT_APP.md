# Streamlit application

## Purpose

`app.py` provides a browser interface to the existing Version 2.0 VoD scenario model. It currently supports per-fan schedule inputs, tariff and financial assumptions, optional measured fan-curve CSV uploads, and energy/financial scenario outputs.

## Run locally

Python 3.10 or later is recommended.

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy with Streamlit Community Cloud

1. Push this repository to GitHub.
2. Sign in to Streamlit Community Cloud with GitHub.
3. Create an app from this repository, select the `main` branch (or the reviewed branch for preview), and set the main file path to `app.py`.
4. Streamlit installs dependencies from the root `requirements.txt`.

The public demonstration should use synthetic or illustrative inputs only. Do not upload mine records, fan curves, survey data, bills, or other confidential information to a public deployment or repository. Use mine data only with explicit written permission and an approved secure environment.

## Current engineering scope

The application has two separate workflows:

- **Fan energy scenario:** calls `vod_v2/vod_model.py` for hourly schedules, tariff costing and financial screening. Individual fans may use an illustrative efficiency curve or a measured single-fan curve against a quadratic system resistance.
- **2D network editor (experimental):** uses editable node and airway tables, user-defined diagram coordinates, and `vod_v2/ventilation_network.py` to calculate steady-state branch airflow, node pressure, pressure loss and fan electrical input. It supports ordinary quadratic-resistance branches, constant-pressure fan boosts and optional measured fan curves supplied in CSV form.

The 2D diagram is a configuration aid. Its node coordinates affect only the drawing, not the hydraulic solution. The editor does not yet provide drag-to-connect drawing, regulator/leakage models, gas/dust/heat calculations, statutory airflow enforcement, transient simulation, or a validated mine-wide model. Minimum airflow is displayed as an informational comparison only.

The application does not calculate statutory airflow requirements, gas/dust concentrations, blast clearance, re-entry time, or safety certification. It does not connect to PLCs, VFDs, sensors, or mine control systems. Outputs are scenario-screening results and require competent engineering review.

## Next development

The experimental multi-branch network solver and its 2D editor are now available as a separate workflow. The next milestone is independent verification against analytical benchmark networks, a trusted ventilation package and measured laboratory data. The solver/editor is not yet coupled to the hourly fan-energy model; do not present the two workflows as one integrated mine-wide optimisation engine.
