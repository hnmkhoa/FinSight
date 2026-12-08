"""Read owner-provided originals unchanged. No inferred bankruptcy outcomes."""
from pathlib import Path
import hashlib
import pytest
import numpy as np
from finsight.contracts import ROOT
from finsight.importers import import_statement
from finsight.financial import calculate_ratios, validate
from finsight.features import strategy_availability


def test_owner_pom_gapped_annual_export():
    path = ROOT / "POM_BCTC_Tom_Tat.xls"
    if not path.exists():
        pytest.skip("Owner sample not redistributed")
    before = hashlib.sha256(path.read_bytes()).hexdigest()
    d = import_statement(path.read_bytes(), path.name)
    assert d.company_id.unique().tolist() == ["POM"]
    assert d.fiscal_year.tolist() == [2021, 2022, 2024, 2025]
    assert set(d.period_type) == {"annual"}
    assert d.query("fiscal_year == 2025").iloc[0].net_income == pytest.approx(-836.45)
    assert d.query("fiscal_year == 2025").iloc[0].equity == pytest.approx(-630.74)
    assert d.currency.isna().all() and not d.unit_confirmed.any()
    assert any("đơn vị" in warning for warning in validate(d)["warnings"])
    # Currency/units explicitly supplied here only to test arithmetic, not inferred from HTML.
    confirmed = import_statement(path.read_bytes(), path.name, currency="VND", unit_scale=1)
    ratios = calculate_ratios(confirmed)
    assert strategy_availability(ratios, "POM", 2022)[1]["eligible"]
    currency_only = import_statement(path.read_bytes(), path.name, currency="VND")
    availability = strategy_availability(calculate_ratios(currency_only), "POM", 2022)
    assert not availability[1]["eligible"] and "đơn vị" in availability[1]["reason"]
    assert np.isnan(ratios.query("fiscal_year == 2024").iloc[0].roa)  # missing 2023
    assert np.isnan(ratios.query("fiscal_year == 2025").iloc[0].roe)  # equity crosses zero
    assert not strategy_availability(ratios, "POM", 2025)[1]["eligible"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == before


def test_owner_vnm_quarters_do_not_become_annual_history():
    path = ROOT / "VNM_BCTC_Tom_Tat.xls"
    if not path.exists():
        pytest.skip("Owner sample not redistributed")
    before = hashlib.sha256(path.read_bytes()).hexdigest()
    d = import_statement(path.read_bytes(), path.name)
    assert d.company_id.unique().tolist() == ["VNM"]
    assert set(d.period_type) == {"quarterly"}
    assert list(zip(d.fiscal_year, d.fiscal_period)) == [(2025, "Q4"), (2026, "Q1"), (2026, "Q2"), (2026, "Q3")]
    assert d.revenue.iloc[0] == pytest.approx(17033.55)
    assert d.net_income.iloc[-1] == pytest.approx(2962.21)  # whole-company, not parent-only 2964.17
    assert calculate_ratios(d).roa.isna().all()
    assert not any(v["eligible"] for v in strategy_availability(calculate_ratios(d), "VNM", 2026).values())
    assert hashlib.sha256(path.read_bytes()).hexdigest() == before
