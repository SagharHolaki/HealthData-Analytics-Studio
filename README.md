# HealthData Analytics Studio

A reproducible analytics demo built with Python and Streamlit using **synthetic, non-identifiable health-style data**.

## Purpose

This project demonstrates a transparent workflow for generating a synthetic cohort, validating and cleaning tabular data, exploring descriptive statistics, and exporting analysis-ready CSV data.

> **Important:** All records are synthetic. This project is for software and analytics demonstration only. It is not a medical device and must not be used for diagnosis, treatment, or clinical decision-making.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

On Windows, activate the environment with `.venv\\Scripts\\activate`.

## Tests

```bash
python -m pytest
```

## Tech stack

- Python
- Pandas and NumPy
- Streamlit
- Plotly
- Pytest

## Data privacy

The app generates data locally and does not require real patient records. Do not upload identifiable or confidential health information.
