# Actual experiment results

Generated from persisted experiment artifacts; never manually entered scores.

Executed 36/36 primary configurations; selected 12 pipelines. Seed 42.

Configuration selection: validation-selection Average Precision. Thresholds: validation F1. Calibration: separate validation half. Final test is independent and never used for selection.

| Model | Selected imbalance | Validation AP | Test n (positive) | Test AP | ROC-AUC | Precision | Recall | F1 | Brier |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| s1_logistic_regression | original | 0.3573 | 2048 (46) | 0.0807 | 0.6859 | 0.0815 | 0.3261 | 0.1304 | 0.0242 |
| s1_svm | smote | 0.4970 | 2048 (46) | 0.1068 | 0.8354 | 0.1062 | 0.2609 | 0.1509 | 0.0231 |
| s1_random_forest | weighted | 0.5557 | 2048 (46) | 0.2035 | 0.8521 | 0.1053 | 0.4348 | 0.1695 | 0.0239 |
| s1_mlp | smote | 0.3737 | 2048 (46) | 0.1026 | 0.8228 | 0.1111 | 0.0652 | 0.0822 | 0.0230 |
| s3_logistic_regression | smote | 0.3646 | 1798 (32) | 0.0888 | 0.7590 | 0.0857 | 0.1875 | 0.1176 | 0.0199 |
| s3_svm | smote | 0.6343 | 1798 (32) | 0.1581 | 0.8219 | 0.1343 | 0.2812 | 0.1818 | 0.0226 |
| s3_random_forest | weighted | 0.6727 | 1798 (32) | 0.1725 | 0.8863 | 0.1600 | 0.1250 | 0.1404 | 0.0206 |
| s3_mlp | smote | 0.2966 | 1798 (32) | 0.1033 | 0.8281 | 0.0896 | 0.5625 | 0.1545 | 0.0256 |
| s5_logistic_regression | smote | 0.4036 | 1557 (26) | 0.1046 | 0.8024 | 0.1026 | 0.3077 | 0.1538 | 0.0189 |
| s5_svm | weighted | 0.6917 | 1557 (26) | 0.1901 | 0.8861 | 0.1333 | 0.6154 | 0.2192 | 0.0183 |
| s5_random_forest | original | 0.8611 | 1557 (26) | 0.1722 | 0.8893 | 0.1429 | 0.1154 | 0.1277 | 0.0188 |
| s5_mlp | weighted | 0.5667 | 1557 (26) | 0.1446 | 0.8888 | 0.1338 | 0.7308 | 0.2262 | 0.0212 |

## Recommendations and interpretation

- S1 validation recommendation: **s1_random_forest**, weighted, validation AP 0.5557.
- S3 validation recommendation: **s3_random_forest**, weighted, validation AP 0.6727.
- S5 validation recommendation: **s5_random_forest**, original, validation AP 0.8611.

Recommendations come from tiny validation cohorts (13/10/8 positives before splitting), not test optimization. Test behavior differs substantially. The S5 validation-selected Random Forest has low test recall. MLP/SVM sometimes recall more cases while issuing many false positives. No Vietnam risk probability or accuracy guarantee follows from these results.

Majority AP equals test prevalence: S1 46/2048; S3 32/1798; S5 26/1557. Accuracy alone is misleading. Baseline metrics, confusion matrices, ROC/PR/reliability curves and timing are in models/registry.json. All 36 validation configurations and warnings are in experiments/configurations.json.

## Matched strategy comparison

All 12 pipelines use the same 1557 test company/reference pairs eligible for all three strategies. Full results: experiments/matched_cohort.json. Differing-cohort AP alone cannot establish the effect of history length.

## Historical backtesting

20 source-labelled test companies, first ten per outcome class by anonymous ID, all S5-eligible. No train/validation companies are included. Histories stop before the target year. These demonstrate the existing test set, not fresh external validation or court-verified Vietnamese cases.

| Model | Correct among 20 | Detected positives / 10 | False positives / 10 |
|---|---:|---:|---:|
| s1_logistic_regression | 13 | 3 | 0 |
| s1_svm | 12 | 2 | 0 |
| s1_random_forest | 15 | 5 | 0 |
| s1_mlp | 10 | 0 | 0 |
| s3_logistic_regression | 12 | 2 | 0 |
| s3_svm | 13 | 3 | 0 |
| s3_random_forest | 12 | 2 | 0 |
| s3_mlp | 15 | 5 | 0 |
| s5_logistic_regression | 12 | 2 | 0 |
| s5_svm | 15 | 5 | 0 |
| s5_random_forest | 11 | 1 | 0 |
| s5_mlp | 17 | 7 | 0 |

## Financial forecasting

PNJ public 2020–2025 statements provide five complete ratio years after the opening year. Linear Regression forecasts only 2026, independently of bankruptcy classification. experiments/forecast_validation.json contains actual forecasts and historical rolling-origin MAE, not future realized error.

## Reproduce

Run download_data.py, prepare_data.py, train_models.py, evaluate_models.py, backtest.py and report_results.py in scripts/. A compatible completed registry is verified and skipped; --force intentionally replaces it. Evaluation reads frozen predictions without test retuning.
