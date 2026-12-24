"""Core functions for a synthetic health-data analytics demonstration.

All generated records are fictional and must not be used for clinical decisions.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = {
    "patient_id",
    "age",
    "sex",
    "bmi",
    "systolic_bp",
    "diastolic_bp",
    "cholesterol",
    "smoking_status",
    "risk_group",
}


@dataclass(frozen=True)
class ValidationResult:
    """Structured result returned by cohort validation."""

    is_valid: bool
    errors: tuple[str, ...]
    warnings: tuple[str, ...]


def generate_cohort(n: int = 500, seed: int = 42) -> pd.DataFrame:
    """Generate a reproducible synthetic cohort with no real patient data."""
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("n must be a positive integer")

    rng = np.random.default_rng(seed)
    age = np.clip(rng.normal(52, 16, n).round(), 18, 90).astype(int)
    sex = rng.choice(["Female", "Male"], size=n, p=[0.51, 0.49])
    bmi = np.clip(rng.normal(26.5, 4.8, n), 16, 48).round(1)

    systolic = np.clip(
        108 + 0.48 * age + 0.55 * (bmi - 25) + rng.normal(0, 13, n),
        85,
        210,
    ).round().astype(int)
    diastolic = np.clip(
        66 + 0.16 * age + 0.25 * (bmi - 25) + rng.normal(0, 8, n),
        45,
        125,
    ).round().astype(int)
    cholesterol = np.clip(
        155 + 0.55 * age + 1.15 * (bmi - 25) + rng.normal(0, 27, n),
        90,
        340,
    ).round().astype(int)

    smoking = rng.choice(
        ["Never", "Former", "Current"], size=n, p=[0.58, 0.24, 0.18]
    )

    risk_score = (
        (age >= 60).astype(int)
        + (bmi >= 30).astype(int)
        + (systolic >= 140).astype(int)
        + (cholesterol >= 240).astype(int)
        + (smoking == "Current").astype(int)
    )
    risk_group = np.select(
        [risk_score <= 1, risk_score <= 3],
        ["Low", "Moderate"],
        default="High",
    )

    return pd.DataFrame(
        {
            "patient_id": [f"SYN-{i:05d}" for i in range(1, n + 1)],
            "age": age,
            "sex": sex,
            "bmi": bmi,
            "systolic_bp": systolic,
            "diastolic_bp": diastolic,
            "cholesterol": cholesterol,
            "smoking_status": smoking,
            "risk_group": risk_group,
        }
    )


def validate_cohort(data: pd.DataFrame) -> ValidationResult:
    """Check required fields, identifiers, ranges, and missing values."""
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(data, pd.DataFrame):
        return ValidationResult(False, ("Input must be a pandas DataFrame.",), ())

    missing_columns = sorted(REQUIRED_COLUMNS - set(data.columns))
    if missing_columns:
        errors.append(f"Missing required columns: {', '.join(missing_columns)}")
        return ValidationResult(False, tuple(errors), ())

    if data.empty:
        errors.append("The cohort contains no records.")

    if data["patient_id"].isna().any():
        errors.append("patient_id contains missing values.")
    if data["patient_id"].duplicated().any():
        errors.append("patient_id contains duplicate identifiers.")

    numeric_ranges = {
        "age": (18, 120),
        "bmi": (10, 80),
        "systolic_bp": (50, 300),
        "diastolic_bp": (30, 200),
        "cholesterol": (50, 600),
    }
    for column, (lower, upper) in numeric_ranges.items():
        values = pd.to_numeric(data[column], errors="coerce")
        if values.isna().any():
            errors.append(f"{column} contains missing or non-numeric values.")
        elif not values.between(lower, upper).all():
            errors.append(f"{column} contains values outside {lower}–{upper}.")

    if data[list(REQUIRED_COLUMNS)].isna().any().any():
        warnings.append("One or more required fields contain missing values.")

    if not set(data["sex"].dropna().unique()).issubset({"Female", "Male"}):
        warnings.append("sex contains values outside the expected categories.")
    if not set(data["smoking_status"].dropna().unique()).issubset(
        {"Never", "Former", "Current"}
    ):
        warnings.append("smoking_status contains unexpected categories.")
    if not set(data["risk_group"].dropna().unique()).issubset(
        {"Low", "Moderate", "High"}
    ):
        warnings.append("risk_group contains unexpected categories.")

    return ValidationResult(not errors, tuple(errors), tuple(warnings))


def summarize_cohort(data: pd.DataFrame) -> dict[str, Any]:
    """Return concise descriptive metrics for a validated cohort."""
    result = validate_cohort(data)
    if not result.is_valid:
        raise ValueError("Cannot summarize invalid cohort: " + "; ".join(result.errors))

    return {
        "n_records": int(len(data)),
        "mean_age": round(float(data["age"].mean()), 1),
        "mean_bmi": round(float(data["bmi"].mean()), 1),
        "mean_systolic_bp": round(float(data["systolic_bp"].mean()), 1),
        "high_risk_pct": round(float(data["risk_group"].eq("High").mean() * 100), 1),
        "missing_cells": int(data[list(REQUIRED_COLUMNS)].isna().sum().sum()),
    }
