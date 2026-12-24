"""Streamlit dashboard for a synthetic health-data cohort."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from healthdata.core import generate_cohort, summarize_cohort, validate_cohort

st.set_page_config(
    page_title="HealthData Analytics Studio",
    page_icon="📊",
    layout="wide",
)

st.title("HealthData Analytics Studio")
st.caption("A reproducible analytics workflow using synthetic cohort data.")

with st.sidebar:
    st.header("Cohort settings")
    cohort_size = st.slider("Number of synthetic records", 100, 5000, 1000, 100)
    seed = st.number_input("Random seed", min_value=0, max_value=1_000_000, value=42)
    st.markdown("---")
    st.caption("All records are fictional. No patient data is uploaded or required.")

cohort = generate_cohort(int(cohort_size), int(seed))
validation = validate_cohort(cohort)
metrics = summarize_cohort(cohort)

st.warning(
    "**Demonstration only:** this dashboard uses synthetic data. "
    "It is not intended for diagnosis, treatment, or clinical decision-making."
)

if validation.is_valid:
    st.success("Data quality check passed.")
else:
    st.error("Data quality check failed: " + "; ".join(validation.errors))

metric_cols = st.columns(5)
metric_cols[0].metric("Records", f"{metrics['n_records']:,}")
metric_cols[1].metric("Mean age", f"{metrics['mean_age']} years")
metric_cols[2].metric("Mean BMI", metrics["mean_bmi"])
metric_cols[3].metric("Mean systolic BP", f"{metrics['mean_systolic_bp']} mmHg")
metric_cols[4].metric("High-risk group", f"{metrics['high_risk_pct']}%")

tab_overview, tab_explore, tab_data = st.tabs(["Overview", "Explore", "Data"])

with tab_overview:
    left, right = st.columns(2)
    with left:
        age_fig = px.histogram(
            cohort, x="age", nbins=20, title="Age distribution",
            labels={"age": "Age (years)"}
        )
        st.plotly_chart(age_fig, use_container_width=True)
    with right:
        risk_counts = cohort["risk_group"].value_counts().rename_axis("Risk group").reset_index(name="Records")
        risk_fig = px.bar(
            risk_counts, x="Risk group", y="Records", color="Risk group",
            title="Synthetic risk-group distribution"
        )
        st.plotly_chart(risk_fig, use_container_width=True)

with tab_explore:
    left, right = st.columns(2)
    with left:
        bmi_fig = px.scatter(
            cohort, x="age", y="bmi", color="risk_group",
            title="BMI versus age", labels={"age": "Age (years)", "bmi": "BMI"}
        )
        st.plotly_chart(bmi_fig, use_container_width=True)
    with right:
        bp_fig = px.box(
            cohort, x="smoking_status", y="systolic_bp", color="smoking_status",
            title="Systolic blood pressure by smoking category",
            labels={"smoking_status": "Smoking status", "systolic_bp": "Systolic BP (mmHg)"}
        )
        st.plotly_chart(bp_fig, use_container_width=True)

with tab_data:
    st.subheader("Synthetic cohort preview")
    st.dataframe(cohort.head(100), use_container_width=True, hide_index=True)
    csv_bytes = cohort.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download full cohort as CSV",
        data=csv_bytes,
        file_name="synthetic_health_cohort.csv",
        mime="text/csv",
    )

st.markdown("---")
st.caption("HealthData Analytics Studio · Synthetic data · Not for clinical use")
