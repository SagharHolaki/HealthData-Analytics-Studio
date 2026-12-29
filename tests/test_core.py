import pandas as pd
import pytest

from healthdata.core import (
    build_markdown_report,
    correlation_matrix,
    generate_cohort,
    missingness_summary,
    summarize_by_group,
    summarize_cohort,
    validate_cohort,
)


def test_generate_cohort_is_reproducible():
    first = generate_cohort(25, seed=7)
    second = generate_cohort(25, seed=7)
    pd.testing.assert_frame_equal(first, second)


def test_generate_cohort_has_expected_shape_and_unique_ids():
    cohort = generate_cohort(40)
    assert cohort.shape == (40, 9)
    assert cohort["patient_id"].is_unique


def test_generate_cohort_rejects_invalid_size():
    with pytest.raises(ValueError):
        generate_cohort(0)


def test_generated_cohort_passes_validation():
    result = validate_cohort(generate_cohort(100))
    assert result.is_valid
    assert result.errors == ()


def test_validation_detects_duplicate_ids():
    cohort = generate_cohort(5)
    cohort.loc[1, "patient_id"] = cohort.loc[0, "patient_id"]
    result = validate_cohort(cohort)
    assert not result.is_valid
    assert any("duplicate" in error for error in result.errors)


def test_validation_detects_missing_columns():
    result = validate_cohort(pd.DataFrame({"patient_id": ["SYN-1"]}))
    assert not result.is_valid
    assert any("Missing required columns" in error for error in result.errors)


def test_validation_warns_about_missing_categories():
    cohort = generate_cohort(5)
    cohort.loc[0, "sex"] = None
    result = validate_cohort(cohort)
    assert result.is_valid
    assert any("categorical fields" in warning for warning in result.warnings)


def test_summary_returns_expected_metrics():
    cohort = generate_cohort(50, seed=11)
    summary = summarize_cohort(cohort)
    assert summary["n_records"] == 50
    assert 18 <= summary["mean_age"] <= 90
    assert 0 <= summary["high_risk_pct"] <= 100


def test_group_summary_returns_counts_and_means():
    cohort = pd.DataFrame({"group": ["A", "A", "B"], "value": [1.0, 3.0, 10.0]})
    result = summarize_by_group(cohort, "group", "value")
    assert result.loc[result["group"] == "A", "count"].iloc[0] == 2
    assert result.loc[result["group"] == "A", "mean"].iloc[0] == 2.0


def test_group_summary_rejects_non_numeric_measure():
    cohort = pd.DataFrame({"group": ["A"], "value": ["text"]})
    with pytest.raises(TypeError):
        summarize_by_group(cohort, "group", "value")


def test_correlation_matrix_uses_numeric_columns():
    cohort = pd.DataFrame({
        "age": [20, 30, 40],
        "bmi": [21.0, 25.0, 29.0],
        "sex": ["F", "M", "F"],
    })
    result = correlation_matrix(cohort)
    assert list(result.columns) == ["age", "bmi"]
    assert result.loc["age", "bmi"] == pytest.approx(1.0)


def test_missingness_summary_reports_counts_and_percentages():
    cohort = pd.DataFrame({
        "age": [20, None, 40, None],
        "sex": ["F", "M", None, "F"],
    })
    result = missingness_summary(cohort).set_index("column")
    assert result.loc["age", "missing_count"] == 2
    assert result.loc["age", "missing_percent"] == 50.0
    assert result.loc["sex", "missing_percent"] == 25.0


def test_missingness_summary_handles_empty_data():
    result = missingness_summary(pd.DataFrame({"age": pd.Series(dtype=float)}))
    assert result.loc[0, "missing_percent"] == 0.0


def test_markdown_report_contains_scope_and_missingness_sections():
    report = build_markdown_report(generate_cohort(20))
    assert "Synthetic demonstration data only" in report
    assert "Cohort overview" in report
    assert "Missing-data profile" in report
