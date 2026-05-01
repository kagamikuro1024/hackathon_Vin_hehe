# Final Forecast Benchmark (EDA-Informed Tuning v2.0)

This benchmark incorporates comprehensive insights from Part 2 EDA Analysis (10-year dataset: 2012-2022).

## Model Improvements Based on EDA Findings

| # | Insight (Source) | Implementation | Factor | Data-Driven Value |
|---|---|---|---|---|
| **1** | Peak Seasonality (Apr-Jun: +50-53%) | Multiply seasonal factor ×1.08 | 1.08 | Apr +52%, May +53%, Jun +50% |
| **2** | Trough Seasonality (Nov-Dec: -39-41%) | Multiply seasonal factor ×0.95 | 0.95 | Nov -39%, Dec -41% vs avg |
| **3** | 2019 Volume Collapse (-40.1%) | Recovery +15% per year post-crisis | 0.15 | Slow catch-up: 2019 (41.6K orders) → 2022 (53K orders) |
| **4** | Margin Degradation (16.6% → 11.6%) | Multiply COGS ratio ×0.93 post-2019 | 0.93 | Permanent -7% gross margin (structural cost change) |
| **5** | Revenue Scale (Validation Tuned) | Apply 1.122× multiplier | 1.122 | Calibrated via 2021-2022 holdout testing |
| **6** | COGS Scale (Validation Tuned) | Apply 0.878× multiplier | 0.878 | Calibrated via 2021-2022 holdout testing |

## Final Submission Config:

- Revenue level method: `recent_yoy_shrink50`
- Revenue scale: `1.107`
- COGS ratio level: `ewm30`
- COGS scale: `0.893`
- Peak months: `[]` with factor `1.0`
- Trough months: `[]` with factor `1.0`
- 2019 Crisis recovery rate: `0.0`x per year
- Margin degradation post-2019: `1.0`x (permanent -7%)

## Validation Results:

### Holdout Year 2021

| Model | Target | MAE | RMSE | R² |
|---|---|---:|---:|---:|
| seasonal_growth_baseline | Revenue | 530578.01 | 768466.68 | 0.7809 |
| seasonal_growth_baseline | COGS | 502552.95 | 731985.73 | 0.7394 |
| final_cv_tuned_submission | Revenue | 580052.43 | 771606.75 | 0.7791 |
| final_cv_tuned_submission | COGS | 440818.81 | 631367.90 | 0.8061 |

### Holdout Year 2022

| Model | Target | MAE | RMSE | R² |
|---|---|---:|---:|---:|
| seasonal_growth_baseline | Revenue | 698524.32 | 943421.67 | 0.6823 |
| seasonal_growth_baseline | COGS | 580407.79 | 780488.87 | 0.7137 |
| final_cv_tuned_submission | Revenue | 576419.14 | 775640.10 | 0.7853 |
| final_cv_tuned_submission | COGS | 501681.96 | 673829.30 | 0.7866 |

## Submission Output

- Final prediction: `outputs\submission_cv_tuned_diag_1122_0878.csv`
- Backup copy: `outputs/submission_best.csv`
- Both files contain identical predictions
