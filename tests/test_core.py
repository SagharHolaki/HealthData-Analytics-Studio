import pandas as pd
import pytest

from healthdata.core import generate_cohort, summarize_cohort, validate_cohort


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


def test_summary_returns_expected_metrics():
    cohort = generate_cohort(50, seed=11)
    summary = summarize_cohort(cohort)
    assert summary["n_records"] == 50
    assert 18 <= summary["mean_age"] <= 90
    assert 0 <= summary["high_risk_pct"] <= 100
