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

The UI calls `vod_v2/vod_model.py`. The underlying model can use an illustrative efficiency curve or a measured single-fan curve intersecting a quadratic system-resistance approximation. It does not use the separate multi-branch network solver in `vod_v2/ventilation_network.py`.

The application does not calculate statutory airflow requirements, gas/dust concentrations, blast clearance, re-entry time, or safety certification. It does not connect to PLCs, VFDs, sensors, or mine control systems. Outputs are scenario-screening results and require competent engineering review.

## Next development

A multi-branch network solver now exists and is checked by unit tests. The next milestone is to validate it against a trusted package and measured data. The visual network editor should be built on top of that validated network representation, rather than presenting disconnected fan calculations as a mine-wide airflow simulation.
