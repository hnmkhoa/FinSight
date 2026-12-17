"""Bounded CSV, genuine Excel and HTML-as-XLS statement adapters."""
from io import BytesIO, StringIO
from pathlib import Path
import re
import unicodedata
import numpy as np
import pandas as pd
from .contracts import FIELDS
from .financial import FinancialError, normalize

MAX_REPORT_BYTES = 25 * 1024 * 1024


def canonical(text):
    s = unicodedata.normalize("NFD", str(text).lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9]+", "_", "".join(c for c in s if unicodedata.category(c) != "Mn")).strip("_")


ALIASES = {
    "ma_ck": "company_id", "ma_cong_ty": "company_id", "ma_chung_khoan": "company_id",
    "ten_cong_ty": "company_name", "nam": "fiscal_year", "year": "fiscal_year", "fyear": "fiscal_year",
    "tai_san_ngan_han": "current_assets", "no_ngan_han": "current_liabilities", "hang_ton_kho": "inventory",
    "tong_tai_san": "total_assets", "no_phai_tra": "total_liabilities", "tong_no_phai_tra": "total_liabilities",
    "von_chu_so_huu": "equity", "doanh_thu_thuan": "revenue", "doanh_thu": "revenue",
    "gia_von_hang_ban": "cost_of_goods_sold", "loi_nhuan_sau_thue": "net_income",
    "doanh_thu_thuan_ve_ban_hang_va_cung_cap_dich_vu": "revenue",
    "loi_nhuan_sau_thue_thu_nhap_doanh_nghiep": "net_income",
    "loi_nhuan_gop_ve_ban_hang_va_cung_cap_dich_vu": "gross_profit",
    "tong_cong_tai_san": "total_assets", "loi_nhuan_sau_thue_chua_phan_phoi": "retained_earnings",
    "bs_tong_tai_san": "total_assets", "bs_tai_san_ngan_han": "current_assets",
    "bs_no_ngan_han": "current_liabilities", "bs_no_phai_tra": "total_liabilities",
    "bs_von_chu_so_huu": "equity", "bs_hang_ton_kho": "inventory",
}


def number(value, locale="en"):
    if value is None or pd.isna(value) or str(value).strip() in ("", "-", "—", "N/A", "NA"):
        return np.nan
    if isinstance(value, (int, float, np.number)):
        return float(value)
    s = str(value).strip().replace("\u00a0", "").replace(" ", "")
    negative = s.startswith("(") and s.endswith(")")
    if negative:
        s = s[1:-1]
    if locale == "vi":
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(",", "")
    try:
        result = float(s)
    except ValueError as exc:
        raise FinancialError(f"Không đọc được số '{value}'. Chọn đúng quy ước dấu phân cách.") from exc
    if not np.isfinite(result):
        raise FinancialError(f"Số không hữu hạn: {value}")
    return -result if negative else result


def read_tables(content, filename, locale="en"):
    suffix = Path(filename).suffix.lower()
    if len(content) > MAX_REPORT_BYTES:
        raise FinancialError("Mỗi tệp tối đa 25 MB.")
    try:
        if suffix == ".csv":
            try:
                text = content.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = content.decode("cp1258")
            return [pd.read_csv(StringIO(text), sep=None, engine="python", dtype=str)]
        if suffix not in (".xls", ".xlsx"):
            raise FinancialError("Chỉ hỗ trợ CSV, XLS hoặc XLSX.")
        if re.search(br"<(html|table|!doctype)\b", content[:4096], re.I):
            return pd.read_html(BytesIO(content), header=0, decimal="," if locale == "vi" else ".", thousands="." if locale == "vi" else ",")
        if content.startswith(b"PK"):
            from zipfile import ZipFile
            with ZipFile(BytesIO(content)) as archive:
                if sum(item.file_size for item in archive.infolist()) > 100 * 1024 * 1024:
                    raise FinancialError("Tệp Excel giải nén vượt 100 MB.")
            return list(pd.read_excel(BytesIO(content), sheet_name=None, engine="openpyxl").values())
        return list(pd.read_excel(BytesIO(content), sheet_name=None, engine="xlrd").values())
    except FinancialError:
        raise
    except Exception as exc:
        raise FinancialError(f"Không đọc được {filename}: {exc}") from exc


def adapt_table(table, locale="en", company_id=None, company_name=None, currency=None, unit_scale=None, mapping=None):
    d = table.copy().dropna(how="all")
    d.columns = [canonical(" ".join(map(str, c)) if isinstance(c, tuple) else c) for c in d.columns]
    d = d.rename(columns={col: (mapping or {}).get(col, ALIASES.get(col, col)) for col in d.columns})
    if d.columns.duplicated().any():
        raise FinancialError("Nhiều cột cùng ánh xạ một trường; sửa tiêu đề hoặc ánh xạ.")
    # Explicit year-column variation: first column contains mapped accounting item names.
    if "fiscal_year" not in d:
        period_cols = {}
        for col in d:
            quarter = re.fullmatch(r"q([1-4])_((?:19|20)\d{2})", col)
            year = re.fullmatch(r"(?:nam_)?((?:19|20)\d{2})(?:_da_kiem_toan)?", col)
            if quarter:
                period_cols[col] = (int(quarter[2]), "quarterly", f"Q{quarter[1]}")
            elif year:
                period_cols[col] = (int(year[1]), "annual", "FY")
        if period_cols:
            label = d.columns[0]
            rows = []
            for col, (year, kind, period) in period_cols.items():
                row = {"fiscal_year": year, "period_type": kind, "fiscal_period": period}
                for _, item in d.iterrows():
                    field = ALIASES.get(canonical(item[label]), canonical(item[label]))
                    if field in FIELDS:
                        if field in row:
                            raise FinancialError(f"Chỉ tiêu {field} xuất hiện nhiều lần; chọn đúng bảng hợp nhất.")
                        row[field] = number(item[col], locale)
                rows.append(row)
            d = pd.DataFrame(rows)
    if "company_id" not in d:
        if company_id:
            d["company_id"] = company_id
        elif "ticker" in d:
            d["company_id"] = d.ticker
    for col, value in {"company_name": company_name, "currency": currency, "unit_scale": unit_scale}.items():
        if value is not None and col not in d:
            d[col] = value
    if "fiscal_year" not in d or not set(FIELDS).intersection(d.columns):
        raise FinancialError("Bố cục chưa hỗ trợ. Dùng mẫu FinSight: mỗi dòng một kỳ; có company_id, fiscal_year và các cột tài chính. Bảng ngang cần nhãn chỉ tiêu và cột năm.")
    for col in FIELDS + ["unit_scale", "fiscal_year"]:
        if col in d:
            d[col] = d[col].map(lambda v: number(v, locale))
    return d


def import_statement(content, filename, *, cafef_only=False, **options):
    # These owner-provided summary exports contain ticker in the filename only;
    # monetary currency/unit and legal company name are not present in the HTML.
    summary = re.fullmatch(r"([A-Za-z0-9]{2,10})_BCTC_Tom_Tat(?:\s*\([0-9]+\))*\.xls", Path(filename).name, re.I)
    if summary and (cafef_only or not options.get("company_id")):
        options["company_id"] = summary[1].upper()
    cafef_format_error = "Vui lòng tải tệp .xls xuất từ mục Báo cáo tài chính tóm tắt trên CafeF."
    if cafef_only and (Path(filename).suffix.lower() != ".xls" or not re.search(br"<(html|table|!doctype)\b", content[:4096], re.I)):
        raise FinancialError(cafef_format_error)
    tables = read_tables(content, filename, options.get("locale", "en"))
    frames, failures = [], []
    for table in tables:
        heading = canonical(table.columns[0]) if len(table.columns) else ""
        if heading == "chi_so_tai_chinh":
            failures.append("Bảng chỉ số do nguồn cung cấp được giữ ngoài đầu vào: FinSight tính lại tỷ lệ từ báo cáo; các năm trong bảng chỉ số không được tính là báo cáo năm.")
            continue
        if cafef_only and heading not in {"ket_qua_kinh_doanh", "can_doi_ke_toan"}:
            continue
        try:
            frame = adapt_table(table, **options)
            frame["source_reference"] = filename
            frames.append(frame)
        except FinancialError as exc:
            failures.append(str(exc))
    if not frames:
        if cafef_only:
            raise FinancialError(" ".join([cafef_format_error, *dict.fromkeys(failures)]))
        raise FinancialError("; ".join(dict.fromkeys(failures)))
    if cafef_only and not options.get("company_id"):
        raise FinancialError(f"Chưa nhận diện được mã doanh nghiệp của tệp {filename}. Nhập mã trong mục Thông tin bổ sung cho tệp.")
    result = normalize(pd.concat(frames, ignore_index=True))
    result["unit_confirmed"] = bool(options.get("unit_scale") is not None or all("unit_scale" in f.columns for f in frames))
    if summary:
        result["ticker"] = options.get("company_id", summary[1].upper())
        result["metadata_basis"] = "Ticker from owner-provided filename; monetary metadata must be confirmed separately."
    origins = ["data_origin"] + [c for c in result if c.endswith("__origin")]
    if any(result[column].isin(["estimated", "forecasted"]).any() for column in origins):
        raise FinancialError("Chỉ nhập báo cáo thực tế hoặc giá trị suy ra từ báo cáo thực. Ước tính/dự phóng được tạo riêng để hiển thị, không nhập như dữ liệu thực.")
    result.attrs["import_warnings"] = failures
    return result
