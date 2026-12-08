import numpy as np
import pandas as pd
import pytest
from finsight.financial import calculate_ratios, FinancialError
from finsight.features import feature_row, build_windows, strategy_availability
from finsight.contracts import feature_names
from finsight.trends import estimate_history, forecast_ratios


@pytest.mark.parametrize("years,dimensions", [(1, 6), (3, 18), (5, 30)])
def test_window_order_and_training_inference_agreement(statements, years, dimensions):
    ratios = calculate_ratios(statements)
    row = feature_row(ratios, "TEST_FIXTURE_ONLY", 2025, years)
    assert row.shape == (1, dimensions)
    assert row.columns.tolist() == feature_names(years)
    targets = pd.DataFrame([{"company_id": "TEST_FIXTURE_ONLY", "reference_year": 2025, "target_year": 2026, "target": 1, "source_partition": "train"}])
    windows, rejected = build_windows(ratios, targets, years)
    assert not rejected
    np.testing.assert_allclose(windows[feature_names(years)], row)


def test_nonconsecutive_window_rejects_and_estimated_input_rejects(statements):
    ratios = calculate_ratios(statements[statements.fiscal_year != 2023])
    with pytest.raises(FinancialError):
        feature_row(ratios, "TEST_FIXTURE_ONLY", 2025, 5)
    statements.loc[5, "data_origin"] = "estimated"
    with pytest.raises(FinancialError):
        feature_row(calculate_ratios(statements), "TEST_FIXTURE_ONLY", 2025, 3)


def test_company_boundary_and_opening_requirement(statements):
    short = calculate_ratios(statements[statements.fiscal_year >= 2021])
    availability = strategy_availability(short, "TEST_FIXTURE_ONLY", 2025)
    assert availability[3]["eligible"] and not availability[5]["eligible"]
    with pytest.raises(FinancialError):
        feature_row(short, "OTHER_FIXTURE", 2025, 1)


def test_display_estimates_never_mutate_actuals(statements):
    ratios = calculate_ratios(statements)
    ratios = ratios[ratios.fiscal_year != 2023]
    original = ratios.copy(deep=True)
    estimated = estimate_history(ratios, start_year=2018)
    assert set(estimated.origin) == {"estimated"}
    assert 2023 in set(estimated.fiscal_year)
    pd.testing.assert_frame_equal(ratios, original)


def test_forecast_one_year_and_history_only(statements):
    ratios = calculate_ratios(statements)
    forecasts = forecast_ratios(ratios)
    current = forecasts[forecasts.ratio == "current_ratio"].iloc[0]
    assert current.fiscal_year == 2026
    assert current.value == pytest.approx(3.4)
    assert current.historical_mae == pytest.approx(0, abs=1e-10)
    assert set(forecasts.origin) == {"forecasted"}
    one = forecast_ratios(ratios.tail(1))
    assert one.value.isna().all()
    two = forecast_ratios(ratios.tail(2), allow_two=True)
    assert two[two.ratio == "current_ratio"].status.iloc[0] == "limited_two_point_scenario"
    assert forecast_ratios(ratios.tail(2)).value.isna().all()
