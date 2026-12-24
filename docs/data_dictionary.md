# Synthetic Cohort Data Dictionary

All values in this project are randomly generated for demonstration. They do not describe real people and are not clinically validated.

| Field | Type | Description | Unit / allowed values |
|---|---|---|---|
| `patient_id` | string | Synthetic row identifier | `SYN-00001` style |
| `age` | integer | Generated age | Years; 18–90 in generated cohorts |
| `sex` | category | Synthetic category | Female, Male |
| `bmi` | float | Generated body mass index | kg/m² |
| `systolic_bp` | integer | Generated systolic blood pressure | mmHg |
| `diastolic_bp` | integer | Generated diastolic blood pressure | mmHg |
| `cholesterol` | integer | Generated total cholesterol-like measure | mg/dL |
| `smoking_status` | category | Generated smoking category | Never, Former, Current |
| `risk_group` | category | Illustrative grouping derived from generated attributes | Low, Moderate, High |

## Interpretation and limitations

- The risk grouping is a simple illustrative rule, not a validated clinical risk score.
- The generated variables are not intended to reproduce a real population distribution.
- Relationships between variables are simulated and should not be interpreted as causal.
- Do not use these data or outputs for diagnosis, treatment, screening, or clinical decisions.
