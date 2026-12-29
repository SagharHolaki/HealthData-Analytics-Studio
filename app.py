"""Interactive Streamlit dashboard for synthetic and uploaded health-style datasets."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from healthdata.core import (
    build_markdown_report,
    correlation_matrix,
    generate_cohort,
    missingness_summary,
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
st.caption("Explore, filter, compare, and export health-style tabular data.")

with st.sidebar:
    st.header("Data source")
    data_source = st.radio("Choose input", ["Synthetic demo cohort", "Upload CSV"])
    if data_source == "Synthetic demo cohort":
        cohort_size = st.slider(
            "Number of synthetic records", 100, 5000, 1000, 100
        )
        seed = st.number_input(
            "Random seed", min_value=0, max_value=1_000_000, value=42
        )
        uploaded_file = None
    else:
        uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])
        template = generate_cohort(10, seed=7)
        st.download_button(
            "Download CSV schema template",
            data=template.to_csv(index=False).encode("utf-8"),
            file_name="healthdata_csv_template.csv",
            mime="text/csv",
        )
        st.caption(
            "Use synthetic or appropriately de-identified data only. "
            "Do not upload identifiable patient information."
        )

if data_source == "Synthetic demo cohort":
    cohort = generate_cohort(int(cohort_size), int(seed))
    source_description = "Locally generated synthetic cohort"
else:
    if uploaded_file is None:
        st.info("Upload a CSV file to begin, or select the synthetic demo cohort.")
        st.stop()
    try:
        cohort = pd.read_csv(uploaded_file)
        source_description = f"Uploaded file: {uploaded_file.name}"
    except Exception as exc:
        st.error(f"Could not read the CSV file: {exc}")
        st.stop()

validation = validate_cohort(cohort)
if not validation.is_valid:
    st.error("Data validation failed:")
    for error in validation.errors:
        st.write(f"- {error}")
    st.info(
        "The CSV must include the fields listed in "
        "the project data dictionary."
    )
    st.stop()

with st.sidebar:
    st.divider()
    st.header("Cohort filters")
    age_min = int(cohort["age"].min())
    age_max = int(cohort["age"].max())
    if age_min < age_max:
        age_limits = st.slider(
            "Age range",
            min_value=age_min,
            max_value=age_max,
            value=(age_min, age_max),
        )
    else:
        age_limits = (age_min, age_max)
        st.caption(f"All records have age {age_min}.")

    sex_options = sorted(cohort["sex"].dropna().astype(str).unique().tolist())
    selected_sex = st.multiselect("Sex", sex_options, default=sex_options)
    smoking_options = sorted(
        cohort["smoking_status"].dropna().astype(str).unique().tolist()
    )
    selected_smoking = st.multiselect(
        "Smoking status", smoking_options, default=smoking_options
    )
    risk_options = sorted(cohort["risk_group"].dropna().astype(str).unique().tolist())
    selected_risk = st.multiselect(
        "Risk group", risk_options, default=risk_options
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

validation_filtered = validate_cohort(filtered)
if not validation_filtered.is_valid:
    st.error("Filtered data validation failed: " + "; ".join(validation_filtered.errors))
    st.stop()

metrics = summarize_cohort(filtered)

st.caption(f"Data source: {source_description}")
st.warning(
    "**Scope and privacy:** This is an exploratory analytics tool. "
    "Synthetic records are fictional. Uploaded data is processed in the running "
    "app; use only data you are authorized to analyze and never upload identifiable "
    "or confidential patient information to a public deployment."
)

for warning in validation_filtered.warnings:
    st.info(warning)
if not validation_filtered.warnings:
    st.success("Structural data-quality checks passed for the selected cohort.")

st.subheader("Selected cohort overview")
metric_cols = st.columns(5)
metric_cols[0].metric("Records", f"{metrics['n_records']:,}")
metric_cols[1].metric("Mean age", f"{metrics['mean_age']} years")
metric_cols[2].metric("Mean BMI", metrics["mean_bmi"])
metric_cols[3].metric("Mean systolic BP", f"{metrics['mean_systolic_bp']} mmHg")
metric_cols[4].metric("Illustrative high-risk group", f"{metrics['high_risk_pct']}%")
st.caption(
    f"Showing {len(filtered):,} of {len(cohort):,} records "
    f"({len(filtered) / len(cohort) * 100:.1f}%)."
)

tab_overview, tab_compare, tab_correlations, tab_quality, tab_data, tab_report = st.tabs(
    ["Overview", "Group comparison", "Correlations", "Data quality", "Data", "Export report"]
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
            title="Risk-group distribution",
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

with tab_quality:
    st.subheader("Missing-data profile")
    quality = missingness_summary(filtered)
    missing_total = int(quality["missing_count"].sum())
    quality_cols = st.columns(3)
    quality_cols[0].metric("Columns", len(quality))
    quality_cols[1].metric("Missing cells", f"{missing_total:,}")
    quality_cols[2].metric(
        "Columns with missing values",
        int(quality["missing_count"].gt(0).sum()),
    )
    st.dataframe(quality, use_container_width=True, hide_index=True)
    if missing_total:
        missing_fig = px.bar(
            quality.loc[quality["missing_count"].gt(0)],
            x="column",
            y="missing_percent",
            title="Missing values by column",
            labels={"column": "Column", "missing_percent": "Missing (%)"},
        )
        st.plotly_chart(missing_fig, use_container_width=True)
        st.info(
            "Missing values are reported, not automatically imputed or removed. "
            "Review the data-generation and collection process before choosing "
            "a missing-data strategy."
        )
    else:
        st.success("No missing values detected in the selected cohort.")

with tab_data:
    st.subheader("Filtered cohort preview")
    st.dataframe(filtered.head(250), use_container_width=True, hide_index=True)
    st.download_button(
        "Download filtered cohort (CSV)",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="healthdata_filtered_cohort.csv",
        mime="text/csv",
    )

with tab_report:
    st.subheader("Download analysis summary")
    st.markdown("The report reflects the currently selected cohort and filters.")
    st.download_button(
        "Download cohort report (Markdown)",
        data=build_markdown_report(filtered),
        file_name="healthdata_cohort_report.md",
        mime="text/markdown",
    )

st.markdown("---")
st.caption("HealthData Analytics Studio · Exploratory analytics · Not for clinical use")
