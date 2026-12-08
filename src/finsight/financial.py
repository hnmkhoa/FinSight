"""Normalization, provenance-aware validation and one canonical ratio calculator."""
import numpy as np
import pandas as pd
from .contracts import FIELDS, KEY, RATIOS


class FinancialError(ValueError):
    pass


def normalize(frame):
    d = frame.copy()
    if d.empty:
        raise FinancialError("Không có bản ghi tài chính. Điền mẫu trước khi nhập.")
    for field in ("company_id", "fiscal_year"):
        if field not in d or d[field].isna().any() or d[field].astype(str).str.strip().eq("").any():
            raise FinancialError(f"Thiếu trường bắt buộc: {field}.")
    year = pd.to_numeric(d.fiscal_year, errors="coerce")
    if year.isna().any() or (year % 1 != 0).any() or (~year.between(1900, 2100)).any():
        raise FinancialError("fiscal_year phải là năm nguyên từ 1900 đến 2100.")
    d["fiscal_year"] = year.astype(int)
    defaults = {"period_type": "annual", "fiscal_period": "FY", "data_origin": "actual",
                "company_name": None, "ticker": None, "industry": None, "exchange": None,
                "currency": None, "unit_scale": 1., "source_reference": "user upload"}
    for col, default in defaults.items():
        if col not in d:
            d[col] = default
        elif default is not None:
            d[col] = d[col].fillna(default)
    d["company_id"] = d.company_id.astype(str).str.strip()
    d["company_name"] = d.company_name.fillna(d.company_id)
    d["period_type"] = d.period_type.str.lower().str.strip()
    if (~d.period_type.isin(["annual", "quarterly", "ytd", "ttm"])).any():
        raise FinancialError("period_type phải là annual, quarterly, ytd hoặc ttm.")
    if (~d.data_origin.isin(["actual", "derived", "estimated", "forecasted"])).any():
        raise FinancialError("data_origin không hợp lệ.")
    invalid_period = ((d.period_type == "annual") & (d.fiscal_period != "FY")) | ((d.period_type == "quarterly") & ~d.fiscal_period.isin(["Q1", "Q2", "Q3", "Q4"]))
    if invalid_period.any():
        raise FinancialError("Kỳ annual cần FY; kỳ quarterly cần Q1, Q2, Q3 hoặc Q4.")
    scale = pd.to_numeric(d.unit_scale, errors="coerce")
    if scale.isna().any() or (~np.isfinite(scale)).any() or (scale <= 0).any():
        raise FinancialError("unit_scale phải là hệ số dương: 1, 1000, 1000000...")
    for field in FIELDS:
        if field not in d:
            d[field] = np.nan
        original = d[field]
        values = pd.to_numeric(original, errors="coerce")
        if (original.notna() & values.isna()).any() or (values.notna() & ~np.isfinite(values)).any():
            raise FinancialError(f"{field}: giá trị số không hợp lệ; kiểm tra định dạng số.")
        d[field] = values * scale
        origin = f"{field}__origin"
        if origin not in d:
            d[origin] = np.where(values.notna(), d.data_origin, "missing")
    d["unit_scale"] = 1.
    d = merge_records(d)
    derived = d.equity.isna() & d.total_assets.notna() & d.total_liabilities.notna()
    d.loc[derived, "equity"] = d.loc[derived, "total_assets"] - d.loc[derived, "total_liabilities"]
    d.loc[derived, "equity__origin"] = "derived"
    return d


def merge_records(d):
    """Combine complementary statements; refuse conflicts rather than taking first/last."""
    if not d.duplicated(KEY).any():
        return d.sort_values(KEY).reset_index(drop=True)
    result = []
    for key, group in d.groupby(KEY, dropna=False, sort=True):
        row = group.iloc[0].copy()
        for col in group.columns:
            vals = group[col].dropna()
            if col == "source_reference":
                row[col] = " | ".join(dict.fromkeys(vals.astype(str)))
            elif len(vals):
                if col in FIELDS:
                    if not np.allclose(vals.astype(float), float(vals.iloc[0]), rtol=1e-9, atol=1e-8):
                        raise FinancialError(f"Dữ liệu trùng mâu thuẫn tại {key}, trường {col}.")
                elif col.endswith("__origin"):
                    vals = vals[vals != "missing"]
                elif len(vals.unique()) > 1:
                    raise FinancialError(f"Thông tin không nhất quán tại {key}: {col}.")
                if len(vals):
                    row[col] = vals.iloc[0]
        result.append(row)
    return pd.DataFrame(result).sort_values(KEY).reset_index(drop=True)


def validate(d):
    warnings = []
    if d.currency.isna().any():
        warnings.append("Chưa xác định tiền tệ. Xác nhận currency trước khi đối chiếu số tiền.")
    if "unit_confirmed" in d and not d.unit_confirmed.all():
        warnings.append("Tệp thiếu đơn vị tiền tệ đã xác nhận. Số tiền đang ở đơn vị nguồn; chọn đúng nghìn/triệu/tỷ khi nhập. Tỷ lệ bình quân chỉ có ý nghĩa nếu các kỳ dùng cùng đơn vị.")
    for company, group in d.groupby("company_id"):
        if group.currency.dropna().nunique() > 1:
            warnings.append(f"{company}: nhiều tiền tệ; không ghép số dư giữa các đồng tiền.")
    full = d[["total_assets", "total_liabilities", "equity"]].notna().all(axis=1)
    mismatch = full & ((d.total_assets - d.total_liabilities - d.equity).abs() > np.maximum(1., d.total_assets.abs() * .01))
    if mismatch.any():
        warnings.append(f"{int(mismatch.sum())} kỳ lệch đẳng thức Tài sản = Nợ + Vốn trên 1%; không tự sửa số liệu.")
    if (d.equity <= 0).any():
        warnings.append("Có vốn chủ sở hữu không dương: ROE và Debt-to-Equity cần diễn giải thận trọng.")
    if (d.inventory < 0).any() or (d.cost_of_goods_sold < 0).any():
        warnings.append("Tồn kho hoặc giá vốn âm; không tự đổi dấu, tỷ lệ liên quan có thể không khả dụng.")
    missing = d[FIELDS[:9]].isna().sum().to_dict()
    if any(missing.values()):
        warnings.append("Thiếu một số trường tài chính. Giá trị thiếu được giữ trống, không thay bằng 0.")
    if (d.period_type != "annual").any():
        warnings.append("Có dữ liệu quý/YTD/TTM: chỉ hiển thị tài chính, không dùng trực tiếp cho mô hình năm.")
    return {"warnings": warnings, "missing_by_field": missing, "identity_mismatch_rows": d.index[mismatch].tolist()}


def safe_divide(numerator, denominator):
    return (numerator / denominator.where(denominator != 0)).replace([np.inf, -np.inf], np.nan)


def calculate_ratios(d):
    out = d.copy().sort_values(KEY).reset_index(drop=True)
    annual = out.period_type.eq("annual")
    out["current_ratio"] = safe_divide(out.current_assets, out.current_liabilities.where(out.current_liabilities > 0))
    out["quick_ratio"] = safe_divide(out.current_assets - out.inventory.where(out.inventory >= 0), out.current_liabilities.where(out.current_liabilities > 0))
    out["debt_to_equity"] = safe_divide(out.total_liabilities, out.equity)
    out["calculation_notes"] = ""
    for field, ratio in [("inventory", "inventory_turnover"), ("equity", "roe"), ("total_assets", "roa")]:
        out[ratio] = np.nan
        for _, idx in out[annual].groupby("company_id").groups.items():
            g = out.loc[idx]
            consecutive = g.fiscal_year.diff().eq(1)
            same_currency = g.currency.notna() & g.currency.eq(g.currency.shift())
            opening = g[field].shift()
            average = (opening + g[field]) / 2
            compatible = consecutive & same_currency
            if field in ("inventory", "total_assets"):
                compatible &= opening.ge(0) & g[field].ge(0) & average.gt(0)
            else:
                compatible &= (opening * g[field] > 0)  # crossing zero is not a meaningful ROE denominator
            numerator = g.cost_of_goods_sold.where(g.cost_of_goods_sold >= 0) if field == "inventory" else g.net_income
            out.loc[idx, ratio] = safe_divide(numerator, average.where(compatible))
    missing = out[RATIOS].isna().any(axis=1)
    out.loc[missing, "calculation_notes"] = "Thiếu đầu vào, số dư đầu năm liền trước tương thích hoặc mẫu số hợp lệ."
    out.loc[~annual, "calculation_notes"] = "Không tính tỷ suất sinh lời/vòng quay năm từ dữ liệu quý/YTD/TTM."
    out.loc[out.equity <= 0, "calculation_notes"] += " Vốn chủ không dương; tỷ lệ âm không biểu thị đòn bẩy thấp."
    # An opening balance from an estimated/forecast record must never yield an
    # apparently actual annual feature, even when the ending record is actual.
    for _, idx in out[annual].groupby("company_id").groups.items():
        g = out.loc[idx]
        for field, ratio in [("inventory", "inventory_turnover"), ("equity", "roe"), ("total_assets", "roa")]:
            actual_opening = g.data_origin.shift().isin(["actual", "derived"]) & g[f"{field}__origin"].shift().isin(["actual", "derived"])
            out.loc[g.index[~actual_opening], ratio] = np.nan
    return out
