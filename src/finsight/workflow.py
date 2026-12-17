"""Prediction-first orchestration and explicit, provenance-preserving source supplementation."""
import hashlib
import json
import pandas as pd
from .contracts import ROOT, FIELDS, RATIOS, KEY
from .financial import FinancialError, calculate_ratios, merge_records
from .features import strategy_availability


def prediction_input_issues(annual, reference):
    """Identify actionable input gaps for the shortest annual strategy."""
    by_year = annual.set_index("fiscal_year")
    if reference not in by_year.index:
        return [f"Cần báo cáo năm {reference} có bảng cân đối kế toán và kết quả kinh doanh."]
    closing = by_year.loc[reference]
    issues = []
    for field, label, ratios in (
        ("cost_of_goods_sold", "Giá vốn hàng bán", "vòng quay tồn kho"),
        ("net_income", "Lợi nhuận sau thuế toàn doanh nghiệp", "ROE và ROA"),
    ):
        if pd.isna(closing[field]):
            issues.append(f"Thiếu {label} trong báo cáo kết quả kinh doanh năm {reference} để tính {ratios}.")
    balances = {
        "inventory": "Hàng tồn kho", "total_assets": "Tổng tài sản",
        "equity": "Vốn chủ sở hữu", "total_liabilities": "Tổng nợ phải trả",
        "current_assets": "Tài sản ngắn hạn", "current_liabilities": "Nợ ngắn hạn",
    }
    for year, fields in ((reference, balances), (reference - 1, tuple(balances)[:3])):
        missing = [balances[field] for field in fields if year not in by_year.index or pd.isna(by_year.loc[year, field])]
        if missing:
            issues.append(f"Cần số dư cuối năm {year}: {', '.join(missing)}.")
    window = annual[annual.fiscal_year.between(reference - 1, reference)]
    unconfirmed = window.currency.isna()
    if "unit_confirmed" in window:
        unconfirmed |= ~window.unit_confirmed.fillna(False).astype(bool)
    if unconfirmed.any():
        years = ", ".join(map(str, sorted(window.loc[unconfirmed, "fiscal_year"].tolist())))
        issues.append(f"Cần xác nhận tiền tệ và đơn vị số tiền cho báo cáo năm {years} trong mục Thông tin bổ sung cho tệp.")
    if window.currency.dropna().nunique() > 1:
        issues.append(f"Báo cáo năm {reference - 1} và {reference} cần dùng cùng loại tiền tệ để tính số dư bình quân.")
    return issues


def prediction_plan(records, entries, company_id, reference_year=None):
    company = records[records.company_id.eq(company_id)]
    annual = company[company.period_type.eq("annual") & company.data_origin.isin(["actual", "derived"])]
    years = sorted(annual.fiscal_year.unique().tolist())
    reference = int(reference_year if reference_year is not None else max(years)) if years else None
    plan = {"company_id": company_id, "annual_years": years, "reference_year": reference,
            "prediction_year": reference + 1 if reference is not None else None,
            "quarterly_count": int(company.period_type.eq("quarterly").sum()), "eligible_strategies": [],
            "availability": {}, "recommended_model": None, "missing_ratios": [],
            "input_issues": [], "status": "insufficient_data"}
    if reference is None:
        return plan
    ratios = calculate_ratios(company[company.fiscal_year <= reference])
    availability = strategy_availability(ratios, company_id, reference)
    eligible = [s for s in (1, 3, 5) if availability[s]["eligible"] and any(e["strategy"] == s and e.get("availability") == "AVAILABLE" for e in entries)]
    latest = ratios[ratios.fiscal_year.eq(reference) & ratios.period_type.eq("annual")]
    if len(latest):
        plan["missing_ratios"] = [ratio for ratio in RATIOS if latest[ratio].isna().any()]
    plan.update(availability=availability, eligible_strategies=eligible)
    if eligible:
        # Prefer complete history length as a product default, never claim it wins
        # across differing cohorts. Rank algorithms only within that strategy.
        preferred = max(eligible)
        models = [e for e in entries if e["strategy"] == preferred and e.get("availability") == "AVAILABLE"]
        best = max(models, key=lambda e: e["validation_metrics"]["average_precision"])
        plan.update(status="ready", recommended_model=best["model_id"])
    elif not entries:
        plan["status"] = "models_unavailable"
    else:
        plan["input_issues"] = prediction_input_issues(annual, reference)
    return plan


def public_annual_history(ticker, path=None):
    """Read already-acquired known-unit annual data; no request/upload to a service."""
    source = path or ROOT / "data/processed/vietnam_normalized.parquet"
    if not source.exists():
        return pd.DataFrame()
    frame = pd.read_parquet(source, filters=[("ticker", "==", str(ticker))])
    if frame.empty or frame.company_id.nunique() != 1:
        return pd.DataFrame()
    frame = frame[frame.period_type.eq("annual") & frame.data_origin.isin(["actual", "derived"])].copy()
    if frame.empty:
        return frame
    end = int(frame.fiscal_year.max())
    frame = frame[frame.fiscal_year.between(end - 5, end)].copy()
    # Verified source item dictionary specifies VND; no inference from magnitudes.
    if not frame.currency.eq("VND").all() or not frame.unit_scale.eq(1).all():
        raise FinancialError("Nguồn công khai chưa có đơn vị VND chuẩn hóa nhất quán.")
    frame["unit_confirmed"] = True
    frame["input_source_kind"] = "public_annual"
    frame["source_company_id"] = frame.company_id
    return frame.sort_values("fiscal_year").reset_index(drop=True)


def supplement_annual_records(records, public, company_id):
    """Explicit user action: add missing annual periods for exactly one ticker.

    Owner annual records win entire overlapping periods, including incomplete ones.
    Uploaded quarters, metadata, original values and other companies are unchanged.
    """
    company = records[records.company_id.eq(company_id)]
    if company.empty or public.empty:
        raise FinancialError("Không có dữ liệu công khai tương thích để bổ sung.")
    tickers = company.ticker.dropna().astype(str).unique() if "ticker" in company else []
    if len(tickers) != 1 or public.ticker.astype(str).nunique() != 1 or tickers[0] != str(public.ticker.iloc[0]):
        raise FinancialError("Mã chứng khoán nguồn công khai không khớp doanh nghiệp đã nhập.")
    if not public.period_type.eq("annual").all() or not public.data_origin.isin(["actual", "derived"]).all():
        raise FinancialError("Chỉ bổ sung báo cáo năm thực tế từ nguồn tương thích.")
    owned_years = set(company[company.period_type.eq("annual")].fiscal_year)
    addition = public[~public.fiscal_year.isin(owned_years)].copy()
    if addition.empty:
        raise FinancialError("Các kỳ năm của nguồn công khai đã có trong dữ liệu; không thay thế báo cáo bạn đã nhập.")
    addition["company_id"] = company_id
    addition["company_name"] = company.company_name.iloc[0]
    original = records.copy()
    if "input_source_kind" not in original:
        original["input_source_kind"] = "uploaded"
    original.attrs = {}
    addition.attrs = {}
    return merge_records(pd.concat([original, addition], ignore_index=True))


def prediction_context(records, entry, company_id, reference_year):
    """Cache only the active company's past actual annual inputs and artifact ID."""
    d = records[records.company_id.eq(company_id) & records.period_type.eq("annual") & (records.fiscal_year <= reference_year)].sort_values(KEY)
    columns = [c for c in [*KEY, *FIELDS, "currency", "unit_confirmed", "data_origin", "source_reference"] if c in d]
    columns += [c for c in d if c.endswith("__origin")]
    digest = hashlib.sha256(pd.util.hash_pandas_object(d[columns], index=False).values.tobytes()).hexdigest()
    return (digest, entry["model_id"], entry["artifact_sha256"], int(reference_year))
