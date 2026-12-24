# Contributing

Thank you for considering a contribution.

## Development setup

1. Use Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Install dependencies with `python -m pip install -r requirements.txt`.

## Before opening a pull request

Run:

- `python -m pytest -q`
- `ruff check .`

Please include tests for new analytical functions and update the documentation when behavior or accepted CSV fields change.

## Scope and safety

This repository is an exploratory software demonstration. Do not add clinical recommendations, unvalidated diagnostic claims, real patient data, credentials, or confidential datasets. Synthetic examples must be clearly labelled as synthetic.
