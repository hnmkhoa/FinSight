import copy
import numpy as np
import pandas as pd
import pytest
from finsight.contracts import ROOT, feature_names
from finsight.modeling import make_pipeline
from finsight.prediction import registry, load_artifact, predict_company, RegistryError


def test_smote_fits_on_train_only():
    rng = np.random.default_rng(8)
    train = rng.normal(size=(40, 6))
    target = np.array([0] * 32 + [1] * 8)
    pipeline = make_pipeline("logistic_regression", "smote", 8)
    pipeline.fit(train, target)
    before = pipeline.named_steps["scale"].mean_.copy()
    pipeline.predict(np.full((3, 6), 1e6))
    np.testing.assert_array_equal(before, pipeline.named_steps["scale"].mean_)
    assert pipeline.named_steps["smote"].sampling_strategy_[1] == 8  # .5 * 32 - 8


def test_artifacts_and_feature_contracts():
    entries = registry()
    if not entries:
        pytest.skip("Real model artifacts require dataset acquisition/training")
    assert len(entries) == 12
    for entry in entries:
        bundle = load_artifact(entry)
        assert bundle["feature_names"] == feature_names(entry["strategy"])
        assert entry["periods"]["train"]["reference_years"][1] < entry["periods"]["validation"]["reference_years"][0]
        assert entry["periods"]["validation"]["reference_years"][1] < entry["periods"]["test"]["reference_years"][0]


def test_registry_rejects_wrong_hash_schema_and_path():
    entries = registry()
    if not entries:
        pytest.skip("Real artifacts unavailable")
    for field, value in [("artifact_sha256", "bad"), ("feature_schema_version", "old"), ("artifact_path", "../outside.joblib")]:
        entry = copy.deepcopy(entries[0])
        entry[field] = value
        with pytest.raises(RegistryError):
            load_artifact(entry)


def test_real_prediction_reproducible_and_future_independent():
    sample = ROOT / "data/samples/PNJ_public_2020_2025.csv"
    if not sample.exists() or not registry():
        pytest.skip("Public PNJ data and real models required")
    from finsight.financial import normalize
    records = normalize(pd.read_csv(sample))
    entry = next(e for e in registry() if e["strategy"] == 3)
    one = predict_company(records, entry, "HSX:PNJ", 2024, explain=False)
    truncated = records[records.fiscal_year <= 2024]
    two = predict_company(truncated, entry, "HSX:PNJ", 2024, explain=False)
    assert one == two
    assert one["prediction_year"] == 2025
    assert one["estimated_years"] == 0


def test_raw_status_not_target_and_anchor_linkage_auditable():
    path = ROOT / "data/processed/outcomes.csv"
    if not path.exists():
        pytest.skip("Processed research data required")
    labels = pd.read_csv(path)
    assert len(labels) == 6190
    assert not labels.company_id.duplicated().any()
    assert (labels.target_year == labels.reference_year + 1).all()
    assert "author-provided" in labels.outcome_basis.iloc[0]
    train = set(labels.query("source_partition == 'train'").company_id)
    test = set(labels.query("source_partition == 'test'").company_id)
    assert not train & test
