"""Run 36 primary configurations; select on validation, then freeze and test 12."""
import argparse
from datetime import datetime, timezone
import importlib.metadata
import json
import time
import warnings
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_sample_weight
from threadpoolctl import threadpool_limits
from finsight.contracts import ROOT, SCHEMA_VERSION, FEATURE_VERSION, feature_names
from finsight.datasets import write_json, checksum
from finsight.modeling import SEED, ALGORITHMS, METHODS, make_pipeline, raw_scores, calibrated_scores
from finsight.evaluation import classification_metrics, threshold_from_validation, curves


def check_splits(data):
    groups = {name: data[data.source_partition == name].copy() for name in ("train", "validation", "test")}
    if any(len(g) == 0 or g.target.nunique() != 2 for g in groups.values()):
        raise ValueError("Each temporal partition must contain both classes.")
    train, val, test = (groups[name] for name in ("train", "validation", "test"))
    if not train.reference_year.max() < val.reference_year.min() <= val.reference_year.max() < test.reference_year.min():
        raise ValueError("Temporal partitions overlap.")
    for a, b in ((train, val), (train, test), (val, test)):
        if set(a.company_id) & set(b.company_id):
            raise ValueError("Archive company independence violated.")
    return groups


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--strategies", nargs="+", type=int, default=[1, 3, 5], choices=[1, 3, 5])
    parser.add_argument("--force", action="store_true", help="Explicitly replace an existing completed run")
    args = parser.parse_args()
    registry_path = ROOT / "models/registry.json"
    if registry_path.exists() and not args.force:
        existing = json.loads(registry_path.read_text(encoding="utf-8"))
        if len(existing.get("models", [])) >= 12:
            from finsight.prediction import load_artifact
            for model in existing["models"]:
                load_artifact(model)
            print("All 12 compatible artifacts verified; skipping retraining. Use --force only for an intentional new experiment.")
            return
    profile = json.loads((ROOT / "data/metadata/dataset_profile.json").read_text(encoding="utf-8"))
    versions = {name: importlib.metadata.version(name) for name in ["finsight", "numpy", "pandas", "scikit-learn", "imbalanced-learn", "joblib"]}
    registry = {"version": "1.0.0", "created_at_utc": datetime.now(timezone.utc).isoformat(), "models": []}
    experiments = []
    selected_predictions = []
    (ROOT / "experiments/predictions").mkdir(parents=True, exist_ok=True)
    for years in args.strategies:
        data = pd.read_parquet(ROOT / f"data/processed/windows_s{years}.parquet")
        groups = check_splits(data)
        train, val, test = (groups[name] for name in ("train", "validation", "test"))
        names = feature_names(years)
        calibration, selection = train_test_split(val, test_size=.5, stratify=val.target, random_state=SEED)
        split_meta = {name: {"reference_years": [int(g.reference_year.min()), int(g.reference_year.max())],
                             "target_years": [int(g.target_year.min()), int(g.target_year.max())],
                             "n": len(g), "positives": int(g.target.sum()), "companies": g.company_id.nunique()}
                      for name, g in groups.items()}
        for algorithm in ALGORITHMS:
            candidates = []
            for method in METHODS:
                model_id = f"s{years}_{algorithm}_{method}"
                print(f"Training {model_id}...", flush=True)
                start = time.perf_counter()
                try:
                    pipeline = make_pipeline(algorithm, method, int(train.target.sum()))
                    fit_options = {}
                    if algorithm == "mlp" and method == "weighted":
                        fit_options["classifier__sample_weight"] = compute_sample_weight("balanced", train.target)
                    with warnings.catch_warnings(record=True) as caught, threadpool_limits(limits=2):
                        warnings.simplefilter("always")
                        pipeline.fit(train[names], train.target, **fit_options)
                    seconds = time.perf_counter() - start
                    score = raw_scores(pipeline, selection[names])
                    threshold = threshold_from_validation(selection.target, score)
                    metrics = classification_metrics(selection.target, score, threshold)
                    record = {"id": model_id, "strategy": years, "algorithm": algorithm, "imbalance": method,
                              "status": "COMPLETED", "validation_selection_raw": metrics,
                              "training_seconds": seconds, "warnings": list(dict.fromkeys(str(w.message) for w in caught)),
                              "training_n": len(train), "training_positives": int(train.target.sum()),
                              "smote_sampling_strategy": .5 if method == "smote" else None,
                              "weighted_method": ("sample_weight balanced" if algorithm == "mlp" else "class_weight balanced") if method == "weighted" else None}
                    experiments.append(record)
                    candidates.append((metrics["average_precision"], method, pipeline, record))
                    print(f"  validation AP={metrics['average_precision']:.4f}, {seconds:.2f}s", flush=True)
                except Exception as exc:
                    experiments.append({"id": model_id, "strategy": years, "algorithm": algorithm, "imbalance": method,
                                        "status": "BLOCKED", "reason": str(exc)})
                write_json(ROOT / "experiments/configurations.json", experiments)
            if not candidates:
                continue
            _, method, pipeline, experiment = max(candidates, key=lambda v: v[0])
            # Calibrate selected pipeline on reserved validation records, never test outcomes.
            calibrator = LogisticRegression(C=1e3, solver="lbfgs", random_state=SEED)
            calibrator.fit(raw_scores(pipeline, calibration[names]).reshape(-1, 1), calibration.target)
            bundle = {"pipeline": pipeline, "calibrator": calibrator, "feature_names": names,
                      "financial_schema_version": SCHEMA_VERSION, "feature_schema_version": FEATURE_VERSION,
                      "reference_values": train[names].median().to_dict()}
            p_val = calibrated_scores(bundle, selection[names])
            threshold = threshold_from_validation(selection.target, p_val)
            selected_id = f"s{years}_{algorithm}"
            artifact = ROOT / f"models/{selected_id}.joblib"
            joblib.dump(bundle, artifact)
            start = time.perf_counter()
            p_test = calibrated_scores(bundle, test[names])
            inference_seconds = time.perf_counter() - start
            metrics = classification_metrics(test.target, p_test, threshold, probability=True)
            prediction = test[["company_id", "reference_year", "target_year", "target"]].copy()
            prediction["score"] = p_test
            prediction["predicted_class"] = (p_test >= threshold).astype(int)
            prediction["model_id"] = selected_id
            prediction["strategy"] = years
            prediction.to_csv(ROOT / f"experiments/predictions/{selected_id}.csv", index=False)
            selected_predictions.append(prediction)
            entry = {"model_id": selected_id, "algorithm": algorithm, "strategy": years, "model_version": "1.0.0",
                     "dataset_version": "US-2022-7f56a80+paper-archive-8bcd8db-anchors",
                     "dataset_sha256": profile["sha256"], "financial_schema_version": SCHEMA_VERSION,
                     "feature_schema_version": FEATURE_VERSION, "ordered_feature_names": names,
                     "preprocessing": "train-only median imputer, 0.5/99.5 percentile clipping, StandardScaler",
                     "imbalance": method, "hyperparameters": str(pipeline.named_steps["classifier"].get_params()),
                     "periods": split_meta, "target_definition": profile["target"],
                     "cutoff": "End of reference fiscal year, accounting-data retrospective proxy; publication times unknown",
                     "classification_threshold": threshold, "score_type": "validation-sigmoid calibrated estimate, US cohort only",
                     "calibration": {"method": "sigmoid", "n": len(calibration), "positives": int(calibration.target.sum()),
                                     "selection_n": len(selection), "slope": float(calibrator.coef_[0, 0]),
                                     "small_sample_warning": "Calibration uses a small held-out validation subset; not a validated Vietnam bankruptcy probability."},
                     "validation_metrics": classification_metrics(selection.target, p_val, threshold, probability=True),
                     "test_metrics": metrics, "test_curves": curves(test.target, p_test),
                     "majority_test_baseline": classification_metrics(test.target, np.zeros(len(test)), .5, probability=True),
                     "training_seconds": experiment["training_seconds"], "test_inference_seconds": inference_seconds,
                     "artifact_path": str(artifact.relative_to(ROOT)), "artifact_sha256": checksum(artifact),
                     "dependency_versions": versions, "availability": "AVAILABLE",
                     "limitations": profile["limitations"]}
            registry["models"].append(entry)
            write_json(registry_path, registry)
    # Matched cohort comparison: same test company/reference years for every strategy and algorithm.
    if selected_predictions:
        all_predictions = pd.concat(selected_predictions, ignore_index=True)
        model_ids = all_predictions.model_id.nunique()
        keys = ["company_id", "reference_year"]
        common = all_predictions.groupby(keys).model_id.nunique()
        common = common[common == model_ids].reset_index()[keys]
        matched = all_predictions.merge(common, on=keys)
        comparison = []
        for model_id, group in matched.groupby("model_id"):
            model = next(m for m in registry["models"] if m["model_id"] == model_id)
            comparison.append({"model_id": model_id, "strategy": model["strategy"], "algorithm": model["algorithm"],
                               "metrics": classification_metrics(group.target, group.score, model["classification_threshold"], probability=True)})
        write_json(ROOT / "experiments/matched_cohort.json", {"n": len(common), "models_compared": model_ids, "results": comparison})
    write_json(ROOT / "experiments/run_summary.json", {"configurations": len(experiments),
               "completed": sum(e["status"] == "COMPLETED" for e in experiments), "selected_models": len(registry["models"]),
               "seed": SEED, "dependency_versions": versions, "selection_metric": "validation-selection Average Precision",
               "calibration_policy": "reserved half of validation; other half selects configuration and F1 threshold; final test evaluated once"})
    print(f"Finished {len(experiments)} configurations and {len(registry['models'])} selected pipelines.")


if __name__ == "__main__":
    main()
