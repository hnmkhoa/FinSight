"""Deterministic independent test-cohort demonstrations, no selected success cases."""
import pandas as pd
from finsight.contracts import ROOT
from finsight.datasets import write_json
from finsight.prediction import registry, predict_company


def main():
    entries = registry()
    if len(entries) < 12:
        raise ValueError("Backtest requires all selected pipelines to compare a matched cohort.")
    data = pd.read_parquet(ROOT / "data/processed/windows_s5.parquet")
    data = data[data.source_partition == "test"].sort_values(["target", "company_id"])
    anchors = pd.read_csv(ROOT / "data/processed/outcomes.csv")
    financials = pd.read_parquet(ROOT / "data/processed/american_normalized.parquet")
    train_ids = set(pd.read_parquet(ROOT / "data/processed/windows_s1.parquet").query("source_partition != 'test'").company_id)
    selected = pd.concat([data[data.target == target].head(10) for target in (0, 1)])
    cases = []
    for row in selected.itertuples(index=False):
        assert row.company_id not in train_ids
        history = financials[(financials.company_id == row.company_id) & (financials.fiscal_year <= row.reference_year)]
        anchor = anchors[anchors.company_id == row.company_id].iloc[0]
        predictions = [predict_company(history, entry, row.company_id, row.reference_year, explain=False) for entry in entries]
        for prediction in predictions:
            prediction["correct"] = prediction["predicted_class"] == row.target
        cases.append({"company_id": row.company_id, "reference_year": row.reference_year, "target_year": row.target_year,
                      "observed_label": row.target, "outcome_source": anchor.outcome_source,
                      "cutoff": "fiscal year end proxy; publication date unavailable", "independent_company": True,
                      "verification_level": "source-labelled research outcome; not independently verified court filing",
                      "predictions": predictions})
    write_json(ROOT / "experiments/backtesting.json", {"selection_policy": "first 10 test companies per source outcome class sorted by anonymous ID, S5 eligible; no selection by correctness",
               "limitations": "These reuse the fixed independent test cohort and are demonstrations, not an additional external validation set. No verified Vietnamese legal bankruptcy cases obtained.",
               "cases": cases})
    print(f"Evaluated {len(cases)} source-labelled historical companies across {len(entries)} selected models.")


if __name__ == "__main__":
    main()
