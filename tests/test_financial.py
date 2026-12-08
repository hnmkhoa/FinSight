import numpy as np
import pandas as pd
import pytest
from finsight.financial import normalize, calculate_ratios, validate, FinancialError
from finsight.contracts import RATIOS


def test_six_formulas_and_opening_balances(statements):
    d = calculate_ratios(statements)
    row = d[d.fiscal_year == 2020].iloc[0]
    assert row.current_ratio == pytest.approx(110 / 50)
    assert row.quick_ratio == pytest.approx((110 - 22) / 50)
    assert row.inventory_turnover == pytest.approx(66 / 21)
    assert row.roe == pytest.approx(11 / 85)
    assert row.roa == pytest.approx(11 / 210)
    assert row.debt_to_equity == pytest.approx(130 / 90)
    assert d.iloc[0][["roe", "roa", "inventory_turnover"]].isna().all()


def test_zero_denominators_are_missing_not_zero(statements):
    statements.loc[1, ["current_liabilities", "equity"]] = 0
    row = calculate_ratios(statements).iloc[1]
    assert np.isnan(row.current_ratio) and np.isnan(row.quick_ratio) and np.isnan(row.debt_to_equity)
    assert "mẫu số" in row.calculation_notes


def test_negative_equity_keeps_leverage_sign_and_warning(statements):
    statements.loc[:1, "equity"] = [-100., -90.]
    row = calculate_ratios(statements).iloc[1]
    assert row.debt_to_equity < 0 and row.roe < 0
    assert any("vốn chủ" in w.lower() for w in validate(statements)["warnings"])
    statements.loc[1, "equity"] = 90.
    assert np.isnan(calculate_ratios(statements).iloc[1].roe)


def test_nonconsecutive_and_currency_incompatible_opening(statements):
    without_2020 = statements[statements.fiscal_year != 2020]
    assert np.isnan(calculate_ratios(without_2020).query("fiscal_year == 2021").iloc[0].roa)
    statements.loc[1, "currency"] = "USD"
    assert np.isnan(calculate_ratios(statements).iloc[1].roa)


def test_estimated_opening_is_not_an_actual_feature(statements):
    statements.loc[0, "data_origin"] = "estimated"
    assert np.isnan(calculate_ratios(statements).iloc[1].roa)


def test_derived_equity_unit_scaling_and_no_overwrite(statements):
    d = statements.iloc[:1].copy()
    d["equity"] = np.nan
    d["unit_scale"] = 1000
    normalized = normalize(d)
    assert normalized.equity.iloc[0] == 80000
    assert normalized.equity__origin.iloc[0] == "derived"
    pd.testing.assert_frame_equal(normalized, normalize(normalized))
    statements.loc[0, "equity"] = 99.
    assert normalize(statements).equity.iloc[0] == 99.
    assert validate(statements)["identity_mismatch_rows"] == [0]


def test_identical_duplicates_merge_conflicting_duplicates_reject(statements):
    assert len(normalize(pd.concat([statements, statements.iloc[:1]], ignore_index=True))) == len(statements)
    bad = statements.iloc[:1].copy()
    bad.loc[0, "total_assets"] = 999
    with pytest.raises(FinancialError, match="mâu thuẫn"):
        normalize(pd.concat([statements, bad], ignore_index=True))


def test_complementary_records_derive_equity_after_merging():
    data = pd.DataFrame([{"company_id": "TEST_ONLY", "fiscal_year": 2025, "total_assets": 100.},
                         {"company_id": "TEST_ONLY", "fiscal_year": 2025, "total_liabilities": 60.}])
    result = normalize(data)
    assert len(result) == 1 and result.equity.iloc[0] == 40.
    assert result.equity__origin.iloc[0] == "derived"


@pytest.mark.parametrize("value", [np.inf, "not-a-number"])
def test_invalid_financial_numbers_reject(statements, value):
    statements["total_assets"] = statements.total_assets.astype(object)
    statements.loc[0, "total_assets"] = value
    with pytest.raises(FinancialError):
        normalize(statements)


def test_quarterly_not_annualized(statements):
    d = statements.iloc[:2].copy()
    d["period_type"] = "quarterly"
    d["fiscal_period"] = "Q4"
    ratios = calculate_ratios(normalize(d))
    assert ratios[["roe", "roa", "inventory_turnover"]].isna().all().all()
    assert ratios.current_ratio.notna().all()


def test_invalid_quarter_period_rejected(statements):
    statements["period_type"] = "quarterly"
    with pytest.raises(FinancialError, match="FY"):
        normalize(statements)
