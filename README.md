# HealthData Analytics Studio

A reproducible healthcare-style data analytics application built with **Python**, **Pandas**, **NumPy**, **Streamlit**, and **Plotly**.

## Features

- Generate reproducible synthetic cohort data with a configurable random seed.
- Upload a CSV and validate its structure and basic value ranges.
- Inspect missing-value counts and percentages by column.
- Filter records by age, sex, smoking category, and illustrative risk group.
- Review cohort-level descriptive metrics and interactive charts.
- Compare numeric measures across selected subgroups.
- Explore a Pearson correlation matrix.
- Export the filtered cohort as CSV and a descriptive Markdown report.
- Run automated tests and lint checks through GitHub Actions.

> **Safety and privacy:** The built-in cohort is entirely synthetic. The illustrative risk grouping is a simple demonstration rule, not a validated clinical score. This software is not a medical device and must not be used for diagnosis, treatment, screening, or clinical decision-making. Do not upload identifiable or confidential patient information, especially to a public deployment.

## Quick start

Requires Python 3.10 or newer.

1. Clone this repository and open its folder.
2. Create and activate a virtual environment:
   - macOS/Linux: `python -m venv .venv && source .venv/bin/activate`
   - Windows PowerShell: `python -m venv .venv; .venv\\Scripts\\Activate.ps1`
3. Install dependencies: `python -m pip install -r requirements.txt`
4. Launch the app: `streamlit run app.py`

## Run tests and lint

- Tests: `python -m pytest -q`
- Lint: `ruff check .`

## CSV upload schema

Uploaded CSV files must contain these columns:

| Column | Expected type / values |
|---|---|
| `patient_id` | Unique, non-empty identifier |
| `age` | Numeric, 18–120 |
| `sex` | Category (Female / Male expected) |
| `bmi` | Numeric, 10–80 |
| `systolic_bp` | Numeric, 50–300 |
| `diastolic_bp` | Numeric, 30–200 |
| `cholesterol` | Numeric, 50–600 |
| `smoking_status` | Never / Former / Current expected |
| `risk_group` | Low / Moderate / High expected |

See [docs/data_dictionary.md](docs/data_dictionary.md) for field definitions and [docs/analysis_methodology.md](docs/analysis_methodology.md) for the analytical workflow.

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
│   ├── data_dictionary.md
│   └── analysis_methodology.md
├── data/
│   └── README.md
├── .github/workflows/
│   └── tests.yml
├── .streamlit/config.toml
├── pyproject.toml
├── requirements.txt
├── CONTRIBUTING.md
└── LICENSE
```

## Analytical limitations

- All generated data is fictional and not calibrated to a real population.
- The risk group is a transparent rule-based illustration, not a clinical risk score.
- Group comparisons are descriptive and not adjusted for confounding.
- Pearson correlation measures linear association and does not establish causality.
- Missing values are profiled but not automatically imputed or removed.
- The app does not perform diagnosis, prediction, or treatment recommendations.

## License

MIT. See [LICENSE](LICENSE). Contributions should follow [CONTRIBUTING.md](CONTRIBUTING.md).
