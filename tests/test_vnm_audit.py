"""Integration checks against actual owner/source data, not synthetic statements."""
import importlib.util
import pytest
from finsight.contracts import ROOT


@pytest.fixture(scope="module")
def actual_vnm_audit(tmp_path_factory):
    required = [ROOT / "VNM_BCTC_Tom_Tat.xls", ROOT / "models/registry.json",
                ROOT / "data/raw/vietnam/data/balance_sheet/HSX.parquet",
                ROOT / "data/raw/vietnam/data/income_statement/HSX.parquet"]
    if not all(path.exists() for path in required):
        pytest.skip("Actual private VNM input, acquired sources and trained registry are required")
    spec = importlib.util.spec_from_file_location("audit_vnm", ROOT / "scripts/audit_vnm.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.run_audit(tmp_path_factory.mktemp("vnm-audit"))


def test_actual_vnm_raw_values_and_independent_ratios(actual_vnm_audit):
    report = actual_vnm_audit
    assert all(row["passed"] for row in report["checks"])
    assert report["summary"]["independent_ratio_values"] == 30
    assert [row["fiscal_year"] for row in report["annual_ratios"]] == list(range(2021,2026))
    # Precomputed cards belong to another source/definition; keep differences visible.
    assert len(report["precomputed_ratio_comparison"]) == 8
    assert report["warnings"]


def test_actual_vnm_manual_features_reproduce_all_pipelines(actual_vnm_audit):
    report = actual_vnm_audit
    assert len(report["model_outputs"]) == 12
    for row in report["model_outputs"]:
        assert row["prediction_year"] == 2026
        assert row["input_years"] == [2026 - row["strategy"], 2025]
        assert row["predicted_class"] == int(row["score"] >= row["threshold"])
    for name in ("ordered_feature_vector", "manual_features_pipeline_score",
                 "uploaded_quarters_do_not_change_annual_inference"):
        checks = [row for row in report["checks"] if row["check"] == name]
        assert len(checks) == 12 and all(row["passed"] for row in checks)
