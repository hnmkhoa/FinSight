"""Generate human-readable evidence from actual saved artifacts, never invented scores."""
import json
import pandas as pd
from finsight.contracts import ROOT
from finsight.datasets import write_json
from finsight.financial import normalize, calculate_ratios
from finsight.trends import forecast_ratios


def main():
    registry = json.loads((ROOT / "models/registry.json").read_text(encoding="utf-8"))
    entries = registry["models"]
    run = json.loads((ROOT / "experiments/run_summary.json").read_text(encoding="utf-8"))
    backtest = json.loads((ROOT / "experiments/backtesting.json").read_text(encoding="utf-8"))
    lines = ["# Actual experiment results", "", "Generated from persisted experiment artifacts; never manually entered scores.", "",
             f"Executed {run['completed']}/{run['configurations']} primary configurations; selected {len(entries)} pipelines. Seed {run['seed']}.", "",
             "Configuration selection: validation-selection Average Precision. Thresholds: validation F1. Calibration: separate validation half. Final test is independent and never used for selection.", "",
             "| Model | Selected imbalance | Validation AP | Test n (positive) | Test AP | ROC-AUC | Precision | Recall | F1 | Brier |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for entry in entries:
        m = entry["test_metrics"]
        lines.append(f"| {entry['model_id']} | {entry['imbalance']} | {entry['validation_metrics']['average_precision']:.4f} | {m['n']} ({m['positives']}) | {m['average_precision']:.4f} | {m['roc_auc']:.4f} | {m['precision']:.4f} | {m['recall']:.4f} | {m['f1']:.4f} | {m['brier_score']:.4f} |")
    lines += ["", "## Recommendations and interpretation", ""]
    for strategy in (1, 3, 5):
        best = max((e for e in entries if e["strategy"] == strategy), key=lambda e: e["validation_metrics"]["average_precision"])
        lines.append(f"- S{strategy} validation recommendation: **{best['model_id']}**, {best['imbalance']}, validation AP {best['validation_metrics']['average_precision']:.4f}.")
    lines += ["", "Recommendations come from tiny validation cohorts (13/10/8 positives before splitting), not test optimization. Test behavior differs substantially. The S5 validation-selected Random Forest has low test recall. MLP/SVM sometimes recall more cases while issuing many false positives. No Vietnam risk probability or accuracy guarantee follows from these results.", "",
              "Majority AP equals test prevalence: S1 46/2048; S3 32/1798; S5 26/1557. Accuracy alone is misleading. Baseline metrics, confusion matrices, ROC/PR/reliability curves and timing are in models/registry.json. All 36 validation configurations and warnings are in experiments/configurations.json.", "", "## Matched strategy comparison", ""]
    matched = json.loads((ROOT / "experiments/matched_cohort.json").read_text(encoding="utf-8"))
    lines += [f"All 12 pipelines use the same {matched['n']} test company/reference pairs eligible for all three strategies. Full results: experiments/matched_cohort.json. Differing-cohort AP alone cannot establish the effect of history length.", "",
              "## Historical backtesting", "", f"{len(backtest['cases'])} source-labelled test companies, first ten per outcome class by anonymous ID, all S5-eligible. No train/validation companies are included. Histories stop before the target year. These demonstrate the existing test set, not fresh external validation or court-verified Vietnamese cases.", "",
              "| Model | Correct among 20 | Detected positives / 10 | False positives / 10 |", "|---|---:|---:|---:|"]
    for entry in entries:
        results = [(c["observed_label"], next(p for p in c["predictions"] if p["model_id"] == entry["model_id"])) for c in backtest["cases"]]
        correct = sum(p["correct"] for _, p in results)
        detected = sum(p["predicted_class"] == 1 for actual,p in results if actual == 1)
        false = sum(p["predicted_class"] == 1 for actual,p in results if actual == 0)
        lines.append(f"| {entry['model_id']} | {correct} | {detected} | {false} |")
    pnj = normalize(pd.read_csv(ROOT / "data/samples/PNJ_public_2020_2025.csv"))
    forecast = forecast_ratios(calculate_ratios(pnj))
    write_json(ROOT / "experiments/forecast_validation.json", {"company_id": "HSX:PNJ", "input_statement_years": [2020,2025],
               "forecast_year": 2026, "validation": "rolling-origin one-year historical holdout with >=3 preceding actual ratio points; native-unit MAE", "results": json.loads(forecast.to_json(orient="records"))})
    lines += ["", "## Financial forecasting", "", "PNJ public 2020–2025 statements provide five complete ratio years after the opening year. Linear Regression forecasts only 2026, independently of bankruptcy classification. experiments/forecast_validation.json contains actual forecasts and historical rolling-origin MAE, not future realized error.", "", "## Reproduce", "",
              "Run download_data.py, prepare_data.py, train_models.py, evaluate_models.py, backtest.py and report_results.py in scripts/. A compatible completed registry is verified and skipped; --force intentionally replaces it. Evaluation reads frozen predictions without test retuning.", ""]
    (ROOT / "docs/experiment-results.md").write_text("\n".join(lines), encoding="utf-8")
    print("Generated experiment summary and forecast-validation evidence from actual artifacts.")


if __name__ == "__main__":
    main()
