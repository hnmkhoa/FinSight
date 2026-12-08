"""Source-backed orchestration checks; no invented labels or outcome metrics."""
import pandas as pd
import pytest
from finsight.contracts import ROOT, FIELDS
from finsight.financial import FinancialError
from finsight.importers import import_statement
from finsight.prediction import registry, predict_company
from finsight.workflow import public_annual_history, supplement_annual_records, prediction_plan, prediction_context


@pytest.fixture
def public_vnm():
    if not (ROOT / "data/processed/vietnam_normalized.parquet").exists():
        pytest.skip("Public annual source must be acquired/prepared")
    return public_annual_history("VNM")


@pytest.fixture
def owner_vnm():
    path = ROOT / "VNM_BCTC_Tom_Tat.xls"
    if not path.exists():
        pytest.skip("Owner original not redistributed")
    return import_statement(path.read_bytes(), path.name)


def test_public_history_is_annual_and_prediction_ready(public_vnm):
    assert public_vnm.fiscal_year.tolist() == list(range(2020, 2026))
    assert public_vnm.currency.eq("VND").all() and public_vnm.unit_confirmed.all()
    plan = prediction_plan(public_vnm, registry(), "HSX:VNM")
    assert plan["eligible_strategies"] == [1, 3, 5]
    assert plan["prediction_year"] == 2026 and plan["recommended_model"].startswith("s5_")


def test_quarters_require_explicit_annual_supplement(owner_vnm, public_vnm):
    original = owner_vnm.copy(deep=True)
    assert prediction_plan(owner_vnm, registry(), "VNM")["status"] == "insufficient_data"
    combined = supplement_annual_records(owner_vnm, public_vnm, "VNM")
    assert len(combined) == 10
    quarters = combined[combined.period_type.eq("quarterly")][original.columns].reset_index(drop=True)
    pd.testing.assert_frame_equal(quarters, original.reset_index(drop=True), check_dtype=False)
    pd.testing.assert_frame_equal(owner_vnm, original)
    assert combined.query("period_type == 'annual'").input_source_kind.eq("public_annual").all()
    plan = prediction_plan(combined, registry(), "VNM")
    assert plan["annual_years"] == list(range(2020,2026)) and plan["quarterly_count"] == 4
    entry = next(e for e in registry() if e["model_id"] == plan["recommended_model"])
    result = predict_company(combined, entry, "VNM", 2025, explain=False)
    assert result["input_years"] == [2021, 2025] and result["prediction_year"] == 2026
    assert result["company_id"] == "VNM" and result["estimated_years"] == 0


def test_different_ticker_rejected_and_owned_year_not_replaced(owner_vnm, public_vnm):
    wrong = public_vnm.copy()
    wrong["ticker"] = "OTHER_TEST_TICKER"
    with pytest.raises(FinancialError, match="không khớp"):
        supplement_annual_records(owner_vnm, wrong, "VNM")
    owned = public_vnm.tail(1).copy()
    owned["company_id"] = "VNM"
    owned["source_reference"] = "TEST-owned-existing-year"
    records = pd.concat([owner_vnm, owned], ignore_index=True)
    combined = supplement_annual_records(records, public_vnm, "VNM")
    latest = combined[(combined.period_type == "annual") & (combined.fiscal_year == 2025)]
    assert len(latest) == 1 and latest.source_reference.iloc[0] == "TEST-owned-existing-year"
    pd.testing.assert_series_equal(latest.iloc[0][FIELDS], owned.iloc[0][FIELDS], check_names=False)


def test_cache_context_excludes_quarters_and_tracks_actual_annual_changes(owner_vnm, public_vnm):
    combined = supplement_annual_records(owner_vnm, public_vnm, "VNM")
    entry = registry()[0]
    before = prediction_context(combined, entry, "VNM", 2025)
    changed = combined.copy()
    changed.loc[changed.period_type.eq("quarterly"), "net_income"] *= 100
    assert prediction_context(changed, entry, "VNM", 2025) == before
    changed.loc[(changed.period_type == "annual") & (changed.fiscal_year == 2025), "net_income"] *= 2
    assert prediction_context(changed, entry, "VNM", 2025) != before


def test_missing_registry_does_not_emit_fake_prediction(public_vnm):
    plan = prediction_plan(public_vnm, [], "HSX:VNM")
    assert plan["status"] == "models_unavailable" and not plan["eligible_strategies"]
    assert plan["recommended_model"] is None
