"""Interactive Streamlit dashboard for synthetic health-data analytics."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from healthdata.core import (
    build_markdown_report,
    correlation_matrix,
    generate_cohort,
    summarize_by_group,
    summarize_cohort,
    validate_cohort,
)

st.set_page_config(
    page_title="HealthData Analytics Studio",
    page_icon="📊",
    layout="wide",
)

st.title("HealthData Analytics Studio")
st.caption("Explore a reproducible synthetic cohort with transparent descriptive analytics.")

with st.sidebar:
    st.header("Cohort generator")
    cohort_size = st.slider(
        "Number of synthetic records", 100, 5000, 1000, 100
    )
    seed = st.number_input(
        "Random seed", min_value=0, max_value=1_000_000, value=42
    )

cohort = generate_cohort(int(cohort_size), int(seed))

with st.sidebar:
    st.divider()
    st.header("Cohort filters")
    age_limits = st.slider(
        "Age range",
        min_value=18,
        max_value=90,
        value=(int(cohort["age"].min()), int(cohort["age"].max())),
    )
    sex_options = sorted(cohort["sex"].unique().tolist())
    selected_sex = st.multiselect("Sex", sex_options, default=sex_options)
    smoking_options = ["Never", "Former", "Current"]
    selected_smoking = st.multiselect(
        "Smoking status", smoking_options, default=smoking_options
    )
    risk_options = ["Low", "Moderate", "High"]
    selected_risk = st.multiselect(
        "Illustrative risk group", risk_options, default=risk_options
    )

filtered = cohort.loc[
    cohort["age"].between(age_limits[0], age_limits[1])
    & cohort["sex"].isin(selected_sex)
    & cohort["smoking_status"].isin(selected_smoking)
    & cohort["risk_group"].isin(selected_risk)
].copy()

if filtered.empty:
    st.warning("No records match the selected filters. Adjust the sidebar filters.")
    st.stop()

validation = validate_cohort(filtered)
if not validation.is_valid:
    st.error("Data validation failed: " + "; ".join(validation.errors))
    st.stop()

metrics = summarize_cohort(filtered)

st.warning(
    "**Synthetic demonstration only:** these records are fictional. "
    "The illustrative risk grouping is not a validated clinical score and "
    "must not be used for diagnosis, treatment, screening, or clinical decisions."
)

if validation.warnings:
    for warning in validation.warnings:
        st.info(warning)
else:
    st.success("Structural data-quality checks passed for the selected cohort.")

st.subheader("Selected cohort overview")
metric_cols = st.columns(5)
metric_cols[0].metric("Records", f"{metrics['n_records']:,}")
metric_cols[1].metric("Mean age", f"{metrics['mean_age']} years")
metric_cols[2].metric("Mean BMI", metrics["mean_bmi"])
metric_cols[3].metric("Mean systolic BP", f"{metrics['mean_systolic_bp']} mmHg")
metric_cols[4].metric("Illustrative high-risk group", f"{metrics['high_risk_pct']}%")
st.caption(
    f"Showing {len(filtered):,} of {len(cohort):,} generated records "
    f"({len(filtered) / len(cohort) * 100:.1f}%)."
)

tab_overview, tab_compare, tab_correlations, tab_data, tab_report = st.tabs(
    ["Overview", "Group comparison", "Correlations", "Data", "Export report"]
)

with tab_overview:
    left, right = st.columns(2)
    with left:
        age_fig = px.histogram(
            filtered,
            x="age",
            nbins=20,
            title="Age distribution",
            labels={"age": "Age (years)"},
        )
        st.plotly_chart(age_fig, use_container_width=True)
    with right:
        risk_counts = (
            filtered["risk_group"]
            .value_counts()
            .rename_axis("Risk group")
            .reset_index(name="Records")
        )
        risk_fig = px.bar(
            risk_counts,
            x="Risk group",
            y="Records",
            color="Risk group",
            title="Illustrative risk-group distribution",
        )
        st.plotly_chart(risk_fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        bmi_fig = px.scatter(
            filtered,
            x="age",
            y="bmi",
            color="risk_group",
            title="BMI versus age",
            labels={"age": "Age (years)", "bmi": "BMI (kg/m²)"},
        )
        st.plotly_chart(bmi_fig, use_container_width=True)
    with right:
        bp_fig = px.box(
            filtered,
            x="smoking_status",
            y="systolic_bp",
            color="smoking_status",
            title="Systolic blood pressure by smoking category",
            labels={
                "smoking_status": "Smoking status",
                "systolic_bp": "Systolic BP (mmHg)",
            },
        )
        st.plotly_chart(bp_fig, use_container_width=True)

with tab_compare:
    st.subheader("Descriptive comparison across subgroups")
    group_column = st.selectbox(
        "Compare groups by", ["sex", "smoking_status", "risk_group"]
    )
    value_column = st.selectbox(
        "Numeric measure",
        ["age", "bmi", "systolic_bp", "diastolic_bp", "cholesterol"],
    )
    group_summary = summarize_by_group(filtered, group_column, value_column)
    st.dataframe(group_summary, use_container_width=True, hide_index=True)
    group_fig = px.bar(
        group_summary,
        x=group_column,
        y="mean",
        error_y="std",
        title=f"Mean {value_column} by {group_column}",
        labels={"mean": f"Mean {value_column}", group_column: group_column},
    )
    st.plotly_chart(group_fig, use_container_width=True)
    st.caption(
        "These are descriptive group summaries. Differences are not adjusted "
        "for confounding and do not imply causation."
    )

with tab_correlations:
    st.subheader("Correlation explorer")
    corr = correlation_matrix(filtered)
    if corr.empty:
        st.info("At least two numeric variables are required.")
    else:
        corr_fig = px.imshow(
            corr,
            text_auto=True,
            zmin=-1,
            zmax=1,
            color_continuous_scale="RdBu_r",
            title="Pearson correlation matrix",
            aspect="auto",
        )
        st.plotly_chart(corr_fig, use_container_width=True)
        st.caption(
            "Correlation measures linear association only. It does not establish "
            "causality or clinical relevance."
        )

with tab_data:
    st.subheader("Filtered synthetic cohort")
    st.dataframe(filtered.head(250), use_container_width=True, hide_index=True)
    st.download_button(
        "Download filtered cohort (CSV)",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="healthdata_filtered_cohort.csv",
        mime="text/csv",
    )

with tab_report:
    st.subheader("Download analysis summary")
    report = build_markdown_report(filtered)
    st.markdown("The report reflects the currently selected cohort and filter settings.")
    st.download_button(
        "Download cohort report (Markdown)",
        data=report,
        file_name="healthdata_cohort_report.md",
        mime="text/markdown",
    )

st.markdown("---")
st.caption("HealthData Analytics Studio · Synthetic data · Not for clinical use")
