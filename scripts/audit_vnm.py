"""Independent source-to-formula-to-pipeline audit of actual VNM inputs."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import numpy as np
import pandas as pd
from bs4 import BeautifulSoup
from finsight.contracts import ROOT
from finsight.financial import calculate_ratios
from finsight.importers import import_statement
from finsight.prediction import registry, predict_company, load_artifact
from finsight.modeling import calibrated_scores
from finsight.features import feature_row
from finsight.workflow import public_annual_history, supplement_annual_records, prediction_plan

RATIO_ORDER = ["current_ratio", "quick_ratio", "inventory_turnover", "roe", "roa", "debt_to_equity"]
HTML_FIELDS = {
    "Doanh thu thuần về bán hàng và cung cấp dịch vụ": "revenue",
    "Giá vốn hàng bán": "cost_of_goods_sold",
    "Lợi nhuận sau thuế thu nhập doanh nghiệp": "net_income",
    "Tài sản ngắn hạn": "current_assets", "Nợ ngắn hạn": "current_liabilities",
    "Hàng tồn kho": "inventory", "Tổng cộng tài sản": "total_assets",
    "Nợ phải trả": "total_liabilities", "Vốn chủ sở hữu": "equity",
}
# Deliberately explicit audit mapping, independent of the adapter's VN_MAP.
SOURCE_FIELDS = {
    "current_assets": "bs_tai_san_ngan_han", "current_liabilities": "bs_no_ngan_han",
    "inventory": "bs_hang_ton_kho_rong_746c904f", "total_assets": "bs_tong_tai_san",
    "total_liabilities": "bs_no_phai_tra", "equity": "bs_von_chu_so_huu_4d280b22",
    "revenue": "is_doanh_so_thuan", "cost_of_goods_sold": "is_gia_von_hang_ban",
    "net_income": "is_lai_lo_thuan_sau_thue", "gross_profit": "is_lai_gop",
    "retained_earnings": "bs_lai_chua_phan_phoi",
}


def amount(text):
    value = text.strip().replace(",", "")
    if value.startswith("(") and value.endswith(")"):
        value = "-" + value[1:-1]
    return Decimal(value)


def run_audit(output=None, browser_exports=False):
    output = output or ROOT / "experiments/vnm-audit"
    output.mkdir(parents=True, exist_ok=True)
    owner_path = ROOT / "VNM_BCTC_Tom_Tat.xls"
    original = owner_path.read_bytes()
    report = {"audited_at_utc": datetime.now(timezone.utc).isoformat(), "checks": [], "warnings": [],
              "scope": "Agreement with actual supplied HTML and downloaded Parquet sources; not an independent audit of original annual-report PDFs or legal bankruptcy outcomes."}

    def check(name, condition, **details):
        report["checks"].append({"check": name, "passed": bool(condition), **details})
        if not condition:
            raise AssertionError(name + ": " + str(details))

    try:
        manifest = json.loads((ROOT / "data/metadata/provenance.json").read_text(encoding="utf-8"))
        raw_paths = [ROOT / "data/raw/vietnam/data" / group / "HSX.parquet" for group in ("balance_sheet", "income_statement")]
        report["source_files"] = []
        for path in [owner_path, *raw_paths]:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            relative = path.relative_to(ROOT).as_posix()
            report["source_files"].append({"path": relative, "sha256": digest})
            known = next((item for item in manifest["files"] if item["file"].replace("\\", "/") == relative), None)
            if known:
                check("raw_source_checksum", digest == known["sha256"], path=relative)
        soup = BeautifulSoup(original, "html.parser")
        tables = soup.find_all("table")
        owner = import_statement(original, owner_path.name)
        check("owner_four_quarter_records", len(owner) == 4 and owner.period_type.eq("quarterly").all())
        check("owner_monetary_metadata_not_invented", owner.currency.isna().all() and not owner.unit_confirmed.any())
        source_quarters = {}
        for table in tables[:2]:
            rows = [[c.get_text(" ", strip=True) for c in row.find_all(["td", "th"])] for row in table.find_all("tr")]
            for row in rows[1:]:
                if not row or row[0] not in HTML_FIELDS:
                    continue
                for period, value in zip(rows[0][1:], row[1:]):
                    match = re.fullmatch(r"(Q[1-4])-(\d{4})", period)
                    key = (int(match[2]), match[1])
                    field = HTML_FIELDS[row[0]]
                    expected = amount(value)
                    source_quarters.setdefault(key, {})[field] = expected
                    actual = owner[(owner.fiscal_year == key[0]) & (owner.fiscal_period == key[1])].iloc[0][field]
                    check("html_financial_field", abs(Decimal(str(actual)) - expected) <= Decimal("0.00000001"), period=period, field=field, value=float(expected))
        quarter_ratios = calculate_ratios(owner)
        for (year, period), row in source_quarters.items():
            direct = {"current_ratio": row["current_assets"] / row["current_liabilities"],
                      "quick_ratio": (row["current_assets"] - row["inventory"]) / row["current_liabilities"],
                      "debt_to_equity": row["total_liabilities"] / row["equity"]}
            actual = quarter_ratios[(quarter_ratios.fiscal_year == year) & (quarter_ratios.fiscal_period == period)].iloc[0]
            for ratio, value in direct.items():
                check("quarter_balance_ratio", np.isclose(actual[ratio], float(value), rtol=1e-12), year=year, period=period, ratio=ratio)
        check("quarterly_annual_return_ratios_unavailable", quarter_ratios[["roe", "roa", "inventory_turnover"]].isna().all().all())
        check("quarterly_only_prediction_is_blocked", prediction_plan(owner, registry(), "VNM")["recommended_model"] is None)

        raw = pd.concat([pd.read_parquet(path, filters=[("ticker", "==", "VNM")]) for path in raw_paths], ignore_index=True)
        raw = raw[raw.year.between(2020,2025)]
        public = public_annual_history("VNM")
        check("six_consecutive_public_annual_years", public.fiscal_year.tolist() == list(range(2020,2026)))
        direct_annual = {}
        for year in range(2020,2026):
            row = {}
            for field, code in SOURCE_FIELDS.items():
                values = raw[(raw.year == year) & (raw.item_code == code)].value
                check("unique_raw_annual_item", len(values) == 1, year=year, field=field)
                row[field] = Decimal(str(values.iloc[0]))
            # Verify accounting relationship before converting the source expense sign.
            identity_error = abs(row["revenue"] + row["cost_of_goods_sold"] - row["gross_profit"])
            check("signed_cogs_gross_profit_identity", identity_error <= max(Decimal(1), abs(row["gross_profit"]) * Decimal("0.01")), year=year)
            check("negative_source_expense_convention", row["cost_of_goods_sold"] < 0, year=year)
            row["cost_of_goods_sold"] = -row["cost_of_goods_sold"]
            normalized = public[public.fiscal_year == year].iloc[0]
            for field, value in row.items():
                check("normalized_value_matches_raw", np.isclose(float(normalized[field]), float(value), rtol=1e-12, atol=.01), year=year, field=field)
            accounting_error = row["total_assets"] - row["total_liabilities"] - row["equity"]
            check("annual_accounting_identity", abs(accounting_error) <= max(Decimal(1), abs(row["total_assets"]) * Decimal("0.01")), year=year, absolute_error=float(accounting_error))
            direct_annual[year] = row
        calculated = calculate_ratios(public)
        manual_ratios = {}
        for year in range(2021,2026):
            current, opening = direct_annual[year], direct_annual[year - 1]
            ratios = {"current_ratio": current["current_assets"] / current["current_liabilities"],
                      "quick_ratio": (current["current_assets"] - current["inventory"]) / current["current_liabilities"],
                      "inventory_turnover": current["cost_of_goods_sold"] / ((opening["inventory"] + current["inventory"]) / 2),
                      "roe": current["net_income"] / ((opening["equity"] + current["equity"]) / 2),
                      "roa": current["net_income"] / ((opening["total_assets"] + current["total_assets"]) / 2),
                      "debt_to_equity": current["total_liabilities"] / current["equity"]}
            manual_ratios[year] = {key: float(value) for key, value in ratios.items()}
            actual = calculated[calculated.fiscal_year == year].iloc[0]
            for ratio, expected in ratios.items():
                check("independent_annual_ratio", np.isclose(actual[ratio], float(expected), rtol=1e-12, atol=1e-12), year=year, ratio=ratio, value=float(expected))
        pd.DataFrame([{"fiscal_year": year, **row} for year, row in manual_ratios.items()]).to_csv(output / "annual-ratios-verified.csv", index=False)
        report["annual_ratios"] = [{"fiscal_year": year, **row} for year, row in manual_ratios.items()]
        report["latest_uploaded_quarter_ratios"] = {ratio: float(quarter_ratios.iloc[-1][ratio]) for ratio in ("current_ratio","quick_ratio","debt_to_equity")}

        # Owner HTML provides precomputed historical ratios. Compare, but never
        # substitute them for verified definitions or claim identical provenance.
        comparison = []
        for table in tables[2:]:
            rows = [[c.get_text(" ",strip=True) for c in row.find_all(["td","th"])] for row in table.find_all("tr")]
            if not rows:
                continue
            for row in rows[1:]:
                if not row:
                    continue
                ratio = "roe" if "(ROEA)" in row[0] else "roa" if "(ROAA)" in row[0] else None
                if ratio:
                    for year, value in zip(rows[0][1:], row[1:]):
                        if str(year).isdigit() and int(year) in manual_ratios and value != "-":
                            supplied = float(amount(value))
                            computed = manual_ratios[int(year)][ratio] * 100
                            comparison.append({"year": int(year), "ratio": ratio, "owner_precomputed_percent": supplied,
                                               "recomputed_public_percent": computed, "difference_percentage_points": computed - supplied})
        report["precomputed_ratio_comparison"] = comparison
        if any(abs(row["difference_percentage_points"]) > .02 for row in comparison):
            report["warnings"].append("Owner HTML precomputed ROEA/ROAA values differ from ratios recomputed from the separate public annual source. Definitions, revisions and publication provenance are not independently reconciled. They are not reused as model features, and no claim of external financial-statement validation is made.")

        combined = supplement_annual_records(owner, public, "VNM")
        check("owner_quarters_preserved", len(combined[combined.period_type == "quarterly"]) == 4)
        annual_only = public.copy()
        annual_only["company_id"] = "VNM"
        outputs = []
        for entry in registry():
            years = entry["strategy"]
            names = [f"{ratio}_t_minus_{2025-year}" for year in range(2026-years,2026) for ratio in RATIO_ORDER]
            values = [manual_ratios[year][ratio] for year in range(2026-years,2026) for ratio in RATIO_ORDER]
            manual = pd.DataFrame([values], columns=names)
            features = feature_row(calculate_ratios(combined), "VNM", 2025, years)
            check("ordered_feature_vector", features.columns.tolist() == names and np.allclose(features.to_numpy(), manual.to_numpy(), rtol=1e-12,atol=1e-12), model_id=entry["model_id"])
            result = predict_company(combined, entry, "VNM", 2025, explain=False)
            direct_score = float(calibrated_scores(load_artifact(entry), manual)[0])
            check("manual_features_pipeline_score", np.isclose(result["score"], direct_score,rtol=1e-12,atol=1e-12), model_id=entry["model_id"])
            check("threshold_and_horizon", result["predicted_class"] == int(direct_score >= entry["classification_threshold"]) and result["prediction_year"] == 2026 and result["estimated_years"] == 0, model_id=entry["model_id"])
            annual_result = predict_company(annual_only, entry, "VNM", 2025, explain=False)
            # Parallel tree aggregation may differ by a floating-point rounding bit.
            check("uploaded_quarters_do_not_change_annual_inference", result["features"] == annual_result["features"] and
                  np.isclose(result["score"], annual_result["score"], rtol=1e-12, atol=1e-12), model_id=entry["model_id"])
            outputs.append({key: result[key] for key in ["model_id","strategy","input_years","prediction_year","predicted_class","score","threshold"]})
        report["model_outputs"] = outputs
        if browser_exports:
            exports = []
            for filename, model_id in [("VNM-prediction-default.json", "s5_random_forest"),
                                       ("VNM-prediction-svm.json", "s5_svm")]:
                path = ROOT / "experiments/ui-prediction-first" / filename
                exported = json.loads(path.read_text(encoding="utf-8"))
                expected = next(row for row in outputs if row["model_id"] == model_id)
                names = [f"{ratio}_t_minus_{2025-year}" for year in range(2021,2026) for ratio in RATIO_ORDER]
                values = [manual_ratios[year][ratio] for year in range(2021,2026) for ratio in RATIO_ORDER]
                check("browser_export_independent_features", list(exported["features"]) == names and
                      np.allclose(list(exported["features"].values()), values, rtol=1e-12, atol=1e-12), file=filename)
                check("browser_export_pipeline_result", all(exported[key] == expected[key] for key in
                      ("model_id", "threshold", "predicted_class")) and
                      np.isclose(exported["score"], expected["score"], rtol=1e-12, atol=1e-12), file=filename)
                check("browser_export_company_and_horizon", exported["company_id"] == "VNM" and
                      exported["input_years"] == [2021,2025] and exported["prediction_year"] == 2026 and
                      exported["actual_years"] == 5 and exported["estimated_years"] == 0, file=filename)
                exports.append(path.relative_to(ROOT).as_posix())
            report["verified_browser_exports"] = exports
        check("original_owner_file_unchanged", hashlib.sha256(owner_path.read_bytes()).hexdigest() == report["source_files"][0]["sha256"])
        report["status"] = "PASSED_WITH_SOURCE_LIMITATIONS" if report["warnings"] else "PASSED"
        report["summary"] = {"passed_checks": len(report["checks"]), "owner_quarters": 4, "annual_years": list(range(2020,2026)), "independent_ratio_values": 30, "model_outputs": len(outputs), "browser_exports": len(report.get("verified_browser_exports", [])), "warnings": len(report["warnings"])}
    except Exception as error:
        report["status"] = "FAILED"
        report["error"] = str(error)
        raise
    finally:
        (output / "audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False),encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser-exports", action="store_true", help="Also verify the two JSON downloads from a completed Playwright run")
    args = parser.parse_args()
    report = run_audit(browser_exports=args.browser_exports)
    print(json.dumps({"status":report["status"],"summary":report["summary"],"warnings":report["warnings"]},indent=2,ensure_ascii=False))
