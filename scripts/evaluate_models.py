"""Verify selected artifacts and reproduce evaluation from frozen predictions (no retuning)."""
import pandas as pd
from finsight.contracts import ROOT
from finsight.prediction import registry, load_artifact
from finsight.datasets import write_json
from finsight.evaluation import classification_metrics


def main():
    checks = []
    for entry in registry():
        load_artifact(entry)
        predictions = pd.read_csv(ROOT / f"experiments/predictions/{entry['model_id']}.csv")
        metrics = classification_metrics(predictions.target, predictions.score, entry["classification_threshold"], probability=True)
        for metric, value in metrics.items():
            old = entry["test_metrics"][metric]
            if isinstance(value, float):
                assert abs(value - old) < 1e-10, (entry["model_id"], metric)
            else:
                assert value == old, (entry["model_id"], metric)
        checks.append({"model_id": entry["model_id"], "artifact_verified": True, "metrics_reproduced": True})
    if not checks:
        raise ValueError("No fitted models; run training first.")
    write_json(ROOT / "experiments/evaluation_verification.json", checks)
    print(f"Verified {len(checks)} model artifacts and frozen test-metric records.")


if __name__ == "__main__":
    main()
