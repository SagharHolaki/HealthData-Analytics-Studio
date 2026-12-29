"""Core functions for a synthetic health-data analytics demonstration.

All generated records are fictional and must not be used for clinical decisions.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = {
    "patient_id", "age", "sex", "bmi", "systolic_bp",
    "diastolic_bp", "cholesterol", "smoking_status", "risk_group",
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
        85, 210,
    ).round().astype(int)
    diastolic = np.clip(
        66 + 0.16 * age + 0.25 * (bmi - 25) + rng.normal(0, 8, n),
        45, 125,
    ).round().astype(int)
    cholesterol = np.clip(
        155 + 0.55 * age + 1.15 * (bmi - 25) + rng.normal(0, 27, n),
        90, 340,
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

    return pd.DataFrame({
        "patient_id": [f"SYN-{i:05d}" for i in range(1, n + 1)],
        "age": age,
        "sex": sex,
        "bmi": bmi,
        "systolic_bp": systolic,
        "diastolic_bp": diastolic,
        "cholesterol": cholesterol,
        "smoking_status": smoking,
        "risk_group": risk_group,
    })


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
        "age": (18, 120), "bmi": (10, 80), "systolic_bp": (50, 300),
        "diastolic_bp": (30, 200), "cholesterol": (50, 600),
    }
    for column, (lower, upper) in numeric_ranges.items():
        values = pd.to_numeric(data[column], errors="coerce")
        if values.isna().any():
            errors.append(f"{column} contains missing or non-numeric values.")
        elif not values.between(lower, upper).all():
            errors.append(f"{column} contains values outside {lower}–{upper}.")

    categorical_columns = ["sex", "smoking_status", "risk_group"]
    if data[categorical_columns].isna().any().any():
        warnings.append("One or more categorical fields contain missing values.")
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


def missingness_summary(data: pd.DataFrame) -> pd.DataFrame:
    """Return missing-value counts and percentages for every input column."""
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")
    total = len(data)
    summary = pd.DataFrame({
        "column": data.columns,
        "data_type": [str(dtype) for dtype in data.dtypes],
        "missing_count": [int(data[column].isna().sum()) for column in data.columns],
    })
    summary["missing_percent"] = (
        summary["missing_count"].div(total).mul(100).round(1)
        if total else 0.0
    )
    return summary.sort_values(
        ["missing_count", "column"], ascending=[False, True]
    ).reset_index(drop=True)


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


def summarize_by_group(
    data: pd.DataFrame, group_column: str, value_column: str
) -> pd.DataFrame:
    """Compare a numeric measure across categories using descriptive statistics."""
    if group_column not in data.columns or value_column not in data.columns:
        raise KeyError("Both selected columns must exist in the cohort.")
    if not pd.api.types.is_numeric_dtype(data[value_column]):
        raise TypeError(f"{value_column} must be numeric.")
    return (
        data.groupby(group_column, dropna=False)[value_column]
        .agg(count="count", mean="mean", median="median", std="std")
        .reset_index()
        .round(2)
    )


def correlation_matrix(data: pd.DataFrame) -> pd.DataFrame:
    """Return pairwise Pearson correlations for numeric variables."""
    numeric = data.select_dtypes(include="number").drop(
        columns=["patient_id"], errors="ignore"
    )
    if numeric.shape[1] < 2:
        return pd.DataFrame()
    return numeric.corr(method="pearson").round(3)


def build_markdown_report(data: pd.DataFrame) -> str:
    """Build a downloadable descriptive report for the currently selected cohort."""
    metrics = summarize_cohort(data)
    generated_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    risk_counts = data["risk_group"].value_counts().to_dict()
    risk_table = [
        "| Risk group | Records |",
        "|---|---:|",
        *[f"| {group} | {count} |" for group, count in risk_counts.items()],
    ]
    missing = missingness_summary(data)
    missing_table = [
        "| Column | Missing values | Missing (%) |",
        "|---|---:|---:|",
        *[
            f"| {row.column} | {row.missing_count} | {row.missing_percent:.1f} |"
            for row in missing.itertuples(index=False)
        ],
    ]
    lines = [
        "# HealthData Analytics Studio — Cohort Summary",
        "",
        f"Generated (UTC): {generated_at}",
        "",
        "> Synthetic demonstration data only. Not for clinical use.",
        "",
        "## Cohort overview",
        "",
        f"- Records: {metrics['n_records']}",
        f"- Mean age: {metrics['mean_age']} years",
        f"- Mean BMI: {metrics['mean_bmi']} kg/m²",
        f"- Mean systolic blood pressure: {metrics['mean_systolic_bp']} mmHg",
        f"- Illustrative high-risk group: {metrics['high_risk_pct']}%",
        f"- Missing cells: {metrics['missing_cells']}",
        "",
        "## Risk-group distribution",
        "",
        *risk_table,
        "",
        "## Missing-data profile",
        "",
        *missing_table,
        "",
        "## Interpretation limits",
        "",
        "All records and groupings are synthetic. The risk group is a simple "
        "illustrative rule, not a validated clinical score. Descriptive patterns "
        "do not establish causality and must not guide patient care.",
        "",
    ]
    return "\n".join(lines)
