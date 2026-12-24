# Exploratory Analysis Methodology

## Workflow

1. **Input:** generate a deterministic synthetic cohort or upload a CSV with the documented schema.
2. **Validation:** check required columns, unique identifiers, missing numeric values, and broad plausibility ranges.
3. **Filtering:** select age range and categories. Summaries and visualizations use only the filtered records.
4. **Descriptive overview:** report record count, mean age, mean BMI, mean systolic blood pressure, and proportion in the illustrative high-risk category.
5. **Subgroup summaries:** calculate count, mean, median, and standard deviation for a selected numeric measure within each selected category.
6. **Correlation:** calculate pairwise Pearson correlations for numeric variables.
7. **Export:** download the filtered table as CSV and a Markdown summary report.

## Statistical interpretation

- Means and medians are descriptive summaries of the selected records.
- Standard deviations describe within-group dispersion; small groups can produce unstable estimates.
- Pearson correlation quantifies linear association between numeric variables.
- No p-values, confidence intervals, causal effects, or adjusted estimates are produced.
- Group differences may reflect confounding, selection, or the synthetic data-generation process.

## Synthetic risk grouping

The generated risk_group field is derived from a simple count of selected simulated attributes. It is included to demonstrate categorical filtering and visualization. It is not a validated risk score, does not estimate an individual's actual risk, and must not be used in healthcare decisions.

## Data governance

The built-in cohort is generated locally and contains no real patient records. For uploaded files, the user is responsible for having appropriate authorization and for removing direct and indirect identifiers. Do not deploy this demonstration with identifiable or confidential patient data. Review the hosting provider's data retention and access controls before using any hosted instance.
