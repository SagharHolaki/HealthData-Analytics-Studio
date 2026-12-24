# HealthData Analytics Studio

A reproducible, portfolio-ready analytics demo built with **Python** and **Streamlit**, using a fully synthetic health-style cohort.

## What it demonstrates

- Reproducible synthetic cohort generation with a configurable random seed
- Data validation for required fields, identifiers, missing values, and plausible ranges
- Descriptive statistics and interactive Plotly visualizations
- Cohort exploration and CSV export
- Automated tests and continuous integration with GitHub Actions

> **Safety and scope:** Every record is fictional. The illustrative risk grouping is not a validated clinical score. This project is a software and analytics demonstration, not a medical device, and must not be used for diagnosis, treatment, screening, or clinical decision-making.

## Quick start

### 1. Create an environment

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows, activate it with `.venv\\Scripts\\activate`.

### 2. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Launch the dashboard

```bash
streamlit run app.py
```

### 4. Run tests

```bash
python -m pytest -q
```

## Project structure

```text
.
├── app.py
├── healthdata/
│   ├── __init__.py
│   └── core.py
├── tests/
│   └── test_core.py
├── docs/
│   └── data_dictionary.md
├── .github/workflows/
│   └── tests.yml
├── .streamlit/
│   └── config.toml
├── pyproject.toml
└── requirements.txt
```

## Data dictionary

See [docs/data_dictionary.md](docs/data_dictionary.md) for field definitions, units, categories, and limitations.

## Technology

Python · Pandas · NumPy · Streamlit · Plotly · Pytest · GitHub Actions

## Data privacy

The application generates its cohort locally and does not require real patient records. Never upload identifiable, confidential, or otherwise sensitive health information to this demo.
