from pathlib import Path
import pandas as pd
from finsight.contracts import ROOT, RATIOS, FIELDS
from finsight.datasets import american_adapter, anchored_outcomes, vietnam_adapter, write_json, checksum
from finsight.financial import calculate_ratios, validate
from finsight.features import build_windows


def main():
    raw_path = ROOT / "data/raw/american/american_bankruptcy_dataset_2022.csv"
    raw = pd.read_csv(raw_path)
    archive_path = ROOT / "data/raw/american/dataset_paper.zip"
    normalized = american_adapter(raw)
    ratios = calculate_ratios(normalized)
    labels, linkage = anchored_outcomes(raw, archive_path)
    processed = ROOT / "data/processed"
    normalized.to_parquet(processed / "american_normalized.parquet", index=False)
    ratios.to_parquet(processed / "american_ratios.parquet", index=False)
    labels.to_csv(processed / "outcomes.csv", index=False)
    report = {"selection": "American 2022 snapshot linked to explicit research archive outcome anchors",
              "raw_rows": len(raw), "raw_companies": raw.company_name.nunique(),
              "financial_years": [int(raw.year.min()), int(raw.year.max())],
              "raw_status_counts_not_annual_targets": raw.status_label.value_counts().to_dict(),
              "raw_missing": raw.isna().sum().to_dict(), "sha256": checksum(raw_path), "archive_sha256": checksum(archive_path),
              "label_linkage": linkage, "normalized_quality": validate(normalized),
              "target": "Archive-author supplied next-year bankruptcy label at fyear; not shifted",
              "splits": "Archive reference-year partitions: train <=2014, validation 2015, test 2016-2018; financial histories may precede these ranges.",
              "strategies": {}, "limitations": ["No publication or actual filing dates: not strict point-in-time validation.",
              "Raw company-level status is NOT used as a firm-year target.", "Unmatched/ambiguous archive records excluded.",
              "Training data do not cover 2021-2025.", "Vietnam external validity unverified.",
              "Source archive labels rely on the author's next-year task definition; anonymous outcomes cannot be legally reverified."]}
    for years in (1, 3, 5):
        windows, rejected = build_windows(ratios, labels, years)
        windows.to_parquet(processed / f"windows_s{years}.parquet", index=False)
        groups = {}
        for name, group in windows.groupby("source_partition"):
            groups[name] = {"rows": len(group), "companies": group.company_id.nunique(), "positives": int(group.target.sum()),
                            "reference_year_min": int(group.reference_year.min()), "reference_year_max": int(group.reference_year.max())}
        report["strategies"][f"S{years}"] = {"eligible": len(windows), "positives": int(windows.target.sum()),
                                                "rejected": len(rejected), "splits": groups}
        write_json(ROOT / f"data/metadata/rejected_s{years}.json", rejected)
    vn_frames, vn_profile = [], []
    for path in sorted((ROOT / "data/raw/vietnam/data").glob("*/*.parquet")):
        frame = pd.read_parquet(path)
        vn_profile.append({"file": str(path.relative_to(ROOT)), "rows": len(frame), "tickers": frame.ticker.nunique(),
                           "min_year": int(frame.year.min()), "max_year": int(frame.year.max()),
                           "missing_values": frame.isna().sum().to_dict(), "has_bankruptcy_label": False,
                           "rows_2021_2025": int(frame.year.between(2021,2025).sum())})
        if path.stem == "HSX" and path.parent.name in ("balance_sheet", "income_statement"):
            vn_frames.append(frame)
    vn = vietnam_adapter(pd.concat(vn_frames, ignore_index=True))
    vn.to_parquet(processed / "vietnam_normalized.parquet", index=False)
    pnj = vn[(vn.ticker == "PNJ") & vn.fiscal_year.between(2020, 2025)]
    # Verified public source data, distinct from the owner's absent original XLS.
    pnj.to_csv(ROOT / "data/samples/PNJ_public_2020_2025.csv", index=False, encoding="utf-8-sig")
    report["vietnam"] = {"raw_files": vn_profile, "mapped_hsx_company_years": len(vn), "mapped_tickers": vn.ticker.nunique(),
                         "mapped_quality": validate(vn), "training_eligible_labeled_samples": 0,
                         "PNJ_public_years": sorted(pnj.fiscal_year.unique().tolist()), "PNJ_quality": validate(pnj)}
    write_json(ROOT / "data/metadata/dataset_profile.json", report)
    print("Profile saved:", {key: value["eligible"] for key,value in report["strategies"].items()}, "linked", linkage["matched"])


if __name__ == "__main__":
    main()
