"""Display-only historical estimates and independent one-year regression forecasts."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from .contracts import RATIOS

NONNEGATIVE = {"current_ratio", "quick_ratio", "inventory_turnover"}


def actual_series(ratios, ratio):
    d = ratios[(ratios.period_type == "annual") & ratios.data_origin.isin(["actual", "derived"])][["fiscal_year", ratio]].dropna()
    return d.sort_values("fiscal_year").drop_duplicates("fiscal_year")


def estimate_history(ratios, start_year=None):
    """Estimate ratios only. Never create financial statements or model inputs."""
    records = []
    annual = ratios[ratios.period_type.eq("annual")]
    if annual.empty:
        return pd.DataFrame(columns=["fiscal_year", "ratio", "value", "origin", "method"])
    start = int(annual.fiscal_year.max()) - 4 if start_year is None else start_year
    for ratio in RATIOS:
        d = actual_series(ratios, ratio)
        if len(d) < 2:
            continue
        for year in range(start, int(d.fiscal_year.max()) + 1):
            if year in set(d.fiscal_year):
                continue
            x = d.fiscal_year.to_numpy()
            y = d[ratio].to_numpy()
            if year < x.min():
                model = LinearRegression().fit(x[:min(3, len(x))].reshape(-1, 1), y[:min(3, len(y))])
                value = float(model.predict([[year]])[0])
                method = "linear backcast, first up to 3 actual points"
            else:
                value = float(np.interp(year, x, y))
                method = "linear interpolation"
            # Equity-dependent sign changes cannot be interpreted safely as a trend.
            if ratio in ("roe", "debt_to_equity") and (annual.equity <= 0).any():
                continue
            if np.isfinite(value) and not (ratio in NONNEGATIVE and value < 0):
                records.append({"fiscal_year": year, "ratio": ratio, "value": value, "origin": "estimated", "method": method})
    return pd.DataFrame(records, columns=["fiscal_year", "ratio", "value", "origin", "method"])


def forecast_ratios(ratios, allow_two=False):
    annual = ratios[ratios.period_type.eq("annual")]
    if annual.empty:
        return pd.DataFrame()
    reference = int(annual.fiscal_year.max())
    records = []
    for ratio in RATIOS:
        d = actual_series(ratios, ratio)
        record = {"ratio": ratio, "fiscal_year": reference + 1, "origin": "forecasted", "value": None,
                  "observations": len(d), "method": "Linear Regression", "status": "insufficient_data", "historical_mae": None}
        if len(d) >= (2 if allow_two else 3) and int(d.fiscal_year.max()) == reference:
            if ratio in ("roe", "debt_to_equity") and (annual.equity <= 0).any():
                record["status"] = "unsupported_nonpositive_equity"
            else:
                model = LinearRegression().fit(d[["fiscal_year"]].to_numpy(), d[ratio])
                value = float(model.predict([[reference + 1]])[0])
                if np.isfinite(value) and not (ratio in NONNEGATIVE and value < 0):
                    record.update(value=value, status="limited_two_point_scenario" if len(d) == 2 else "available")
                    errors = []
                    for idx in range(3, len(d)):
                        past = d.iloc[:idx]
                        if int(d.iloc[idx].fiscal_year) != int(past.fiscal_year.max()) + 1:
                            continue
                        p = LinearRegression().fit(past[["fiscal_year"]].to_numpy(), past[ratio]).predict([[d.iloc[idx].fiscal_year]])[0]
                        errors.append(abs(p - d.iloc[idx][ratio]))
                    record["historical_mae"] = float(np.mean(errors)) if errors else None
                else:
                    record["status"] = "invalid_extrapolation"
        records.append(record)
    return pd.DataFrame(records)
