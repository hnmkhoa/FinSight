"""One shared, ordered annual feature contract for training and inference."""
import numpy as np
import pandas as pd
from .contracts import RATIOS, FIELDS, feature_names
from .financial import FinancialError


def feature_row(ratios, company_id, reference_year, years):
    names = feature_names(years)
    d = ratios[(ratios.company_id == company_id) & ratios.period_type.eq("annual")]
    d = d[d.fiscal_year.between(reference_year - years + 1, reference_year)].sort_values("fiscal_year")
    expected = list(range(reference_year - years + 1, reference_year + 1))
    if d.fiscal_year.tolist() != expected:
        raise FinancialError(f"Cần {years} năm tài chính liên tiếp {expected}; tỷ lệ bình quân còn cần số dư đầu năm trước đó.")
    if not d.data_origin.isin(["actual", "derived"]).all():
        raise FinancialError("Dự báo nghiêm ngặt chỉ dùng dữ liệu thực và giá trị suy ra từ dữ liệu thực.")
    for field in FIELDS:
        if f"{field}__origin" in d and d[f"{field}__origin"].isin(["estimated", "forecasted"]).any():
            raise FinancialError("Không dùng trường ước tính/dự phóng làm đầu vào phân loại.")
    if d.currency.isna().any() or d.currency.nunique() != 1:
        raise FinancialError("Cần xác nhận một loại tiền tệ nhất quán cho toàn bộ cửa sổ.")
    if "unit_confirmed" in d and not d.unit_confirmed.all():
        raise FinancialError("Cần xác nhận đơn vị tiền tệ trong tùy chọn nhập; không suy đoán nghìn/triệu/tỷ từ số liệu.")
    vals = d[RATIOS].to_numpy(dtype=float).flatten()
    if not np.isfinite(vals).all():
        missing = [names[i] for i, value in enumerate(vals) if not np.isfinite(value)]
        raise FinancialError("Thiếu tỷ lệ hợp lệ: " + ", ".join(missing) + ". Kiểm tra số dư đầu năm, mẫu số và tiền tệ.")
    return pd.DataFrame([vals], columns=names)


def build_windows(ratios, outcomes, years):
    frames, rejected = [], []
    for row in outcomes.itertuples(index=False):
        try:
            features = feature_row(ratios, row.company_id, row.reference_year, years)
            features["company_id"] = row.company_id
            features["reference_year"] = row.reference_year
            features["target_year"] = row.target_year
            features["target"] = row.target
            features["source_partition"] = row.source_partition
            frames.append(features)
        except FinancialError as exc:
            rejected.append({"company_id": row.company_id, "reference_year": row.reference_year, "reason": str(exc)})
    return (pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=feature_names(years) + ["company_id", "reference_year", "target_year", "target", "source_partition"])), rejected


def strategy_availability(ratios, company_id, reference_year):
    result = {}
    for years in (1, 3, 5):
        try:
            feature_row(ratios, company_id, reference_year, years)
            result[years] = {"eligible": True, "reason": "Đủ tỷ lệ từ dữ liệu năm thực tế."}
        except FinancialError as exc:
            result[years] = {"eligible": False, "reason": str(exc)}
    return result
