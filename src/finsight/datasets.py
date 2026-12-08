"""Source mappings and conservative linkage to explicit research outcome anchors."""
import hashlib
import json
from zipfile import ZipFile
import numpy as np
import pandas as pd
from .contracts import ROOT
from .financial import normalize, FinancialError

US_MAP = {"X1": "current_assets", "X2": "cost_of_goods_sold", "X5": "inventory",
          "X6": "net_income", "X10": "total_assets", "X13": "gross_profit",
          "X14": "current_liabilities", "X15": "retained_earnings", "X16": "revenue", "X17": "total_liabilities"}
ARCHIVE_MAP = {"current_assets": "X1", "total_assets": "X10", "cost_of_goods_sold": "X2",
               "total_long_term_debt": "X11", "depreciation_and_amortization": "X3",
               "ebit": "X12", "ebitda": "X4", "gross_profit": "X13", "inventory": "X5",
               "total_current_liabilities": "X14", "net_income": "X6", "retained_earnings": "X15",
               "total_receivables": "X7", "total_revenue": "X16", "market_value": "X8",
               "total_liabilities": "X17", "net_sales": "X9", "total_operating_expenses": "X18"}


def american_adapter(raw):
    if "year" not in raw:
        raise FinancialError("Dùng snapshot 2022 có year; mapping 2024 khác và chưa được chấp nhận.")
    d = raw.rename(columns=US_MAP | {"company_name": "company_id", "year": "fiscal_year"}).copy()
    d["currency"] = "USD"
    d["unit_scale"] = 1_000_000  # accounting values in USD millions, as published
    d["source_reference"] = "sowide/bankruptcy_dataset@7f56a80:american_bankruptcy_dataset.csv"
    d["data_origin"] = "actual"
    # status_label is lifetime company status in this file; NEVER an annual target.
    return normalize(d.drop(columns=["status_label"] + [c for c in d if c.startswith("X")]))


def anchored_outcomes(raw, archive_path):
    """Use only authored reference-year records; never invent event dates from panel ends.

    Archive prefixes 1/2/3 correspond to fyear-2/fyear-1/fyear. Match all 18
    accounting values in all three years. Reject ambiguous or inconsistent links.
    """
    archive_rows = []
    with ZipFile(archive_path) as archive:
        for split in ("train", "validation", "test"):
            frame = pd.read_csv(archive.open(f"dataset_paper/financial_{split}.csv"))
            frame["source_partition"] = split
            archive_rows.append(frame)
    anchors = pd.concat(archive_rows, ignore_index=True)
    lookup = {}
    for company, group in raw.groupby("company_name", sort=False):
        for _, row in group.iterrows():
            key = (int(row.year), round(float(row.X10), 5), round(float(row.X1), 5))
            lookup.setdefault(key, []).append((company, row))
    histories = {str(company): g.set_index(g.year.astype(int)) for company, g in raw.groupby("company_name")}
    matches, rejected = [], []
    cols = list(ARCHIVE_MAP.values())
    for _, row in anchors.iterrows():
        year = int(row.fyear)
        key = (year, round(float(row['3_total_assets']), 5), round(float(row['3_current_assets']), 5))
        candidates = []
        for company, _ in lookup.get(key, []):
            history = histories[company]
            valid = True
            for prefix in (1, 2, 3):
                fiscal_year = year - (3 - prefix)
                if fiscal_year not in history.index:
                    valid = False
                    break
                expected = np.array([row[f"{prefix}_{field}"] for field in ARCHIVE_MAP], dtype=float)
                actual = history.loc[fiscal_year, cols].to_numpy(dtype=float)
                if actual.ndim != 1 or not np.allclose(actual, expected, rtol=1e-6, atol=1e-6):
                    valid = False
                    break
            if valid and history.iloc[0].status_label == row.status_label:
                candidates.append(company)
        if len(candidates) == 1:
            matches.append({"company_id": candidates[0], "reference_year": year,
                            "target_year": year + 1, "target": int(row.status_label == "failed"),
                            "archive_company_id": row.cik, "source_partition": row.source_partition,
                            "outcome_source": f"dataset_paper/financial_{row.source_partition}.csv",
                            "outcome_basis": "author-provided next-year task label; no filing date available"})
        else:
            rejected.append({"archive_company_id": row.cik, "reference_year": year, "candidate_count": len(candidates)})
    labels = pd.DataFrame(matches)
    if labels.company_id.duplicated().any():
        raise FinancialError("Unresolved many-to-one archive linkage; refuse training.")
    return labels, {"archive_records": len(anchors), "matched": len(matches), "rejected": rejected,
                    "method": "unique all-18-field agreement across three consecutive years, rtol=1e-6, atol=1e-6"}


VN_MAP = {
    "bs_tong_tai_san": "total_assets", "bs_tai_san_ngan_han": "current_assets",
    "bs_no_ngan_han": "current_liabilities", "bs_no_phai_tra": "total_liabilities",
    "bs_von_chu_so_huu_4d280b22": "equity", "bs_hang_ton_kho_rong_746c904f": "inventory",
    "is_doanh_so_thuan": "revenue", "is_gia_von_hang_ban": "cost_of_goods_sold",
    "is_lai_lo_thuan_sau_thue": "net_income", "is_lai_gop": "gross_profit",
    "bs_lai_chua_phan_phoi": "retained_earnings",
}


def vietnam_adapter(long_frame):
    """Explicit common non-bank HSX mapping; unsupported items remain missing."""
    d = long_frame[long_frame.item_code.isin(VN_MAP)].copy()
    d["field"] = d.item_code.map(VN_MAP)
    key = ["ticker", "year", "exchange", "field"]
    if d.duplicated(key).any():
        raise FinancialError("Vietnam source has duplicate mapped financial items.")
    wide = d.pivot(index=["ticker", "year", "exchange"], columns="field", values="value").reset_index()
    wide = wide.rename(columns={"year": "fiscal_year"})
    wide["company_id"] = wide.exchange + ":" + wide.ticker
    wide["company_name"] = wide.ticker  # no invented legal company name
    wide["currency"] = "VND"
    wide["source_reference"] = "thanhnp-uel/vietnam-listed-companies-financial-statements v1.0.0; source-file references in raw parquet"
    # Source uses negative expenses. Verify the accounting relationship BEFORE conversion.
    valid = wide.cost_of_goods_sold.lt(0) & np.isclose(wide.revenue + wide.cost_of_goods_sold, wide.gross_profit, rtol=.01, atol=1)
    wide.loc[valid, "cost_of_goods_sold"] *= -1
    wide["cost_of_goods_sold__origin"] = np.where(valid, "derived", np.where(wide.cost_of_goods_sold.notna(), "actual", "missing"))
    wide["cost_sign_conversion_verified"] = valid
    return normalize(wide)


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
