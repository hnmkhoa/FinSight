# Source-specific field mappings

Canonical code: `src/finsight/datasets.py`. Formula/feature versions are in `contracts.py`. Do not apply 2022 X mappings to the reordered 2024 CSV.

| Common field | US original 2022 | Vietnam supported HSX item |
|---|---|---|
| current_assets | X1 | bs_tai_san_ngan_han |
| current_liabilities | X14 | bs_no_ngan_han |
| inventory | X5 | bs_hang_ton_kho_rong_746c904f (net carrying value) |
| total_assets | X10 | bs_tong_tai_san |
| total_liabilities | X17 | bs_no_phai_tra |
| equity | derived assets − total liabilities | bs_von_chu_so_huu_4d280b22 |
| revenue | X16 | is_doanh_so_thuan |
| cost_of_goods_sold | X2 | is_gia_von_hang_ban; negative expense sign converted only after gross-profit identity verification |
| net_income | X6 | is_lai_lo_thuan_sau_thue (whole-company after-tax result) |
| gross_profit | X13 | is_lai_gop |
| retained_earnings | X15 | bs_lai_chua_phan_phoi |

US IDs are anonymous source identifiers, not real tickers. Accounting amounts are interpreted as USD millions in the 2022 source convention and normalized by 1e6; ratio features are invariant to this common scale, but absolute US dollar charts rely on that source convention. Do not claim audited dollar precision or mix different currencies. Vietnamese item_dictionary.csv identifies VND units; normalized base amounts are VND. Raw signed expenses and net/gross inventories remain preserved in raw source bytes. Source normalization is a derived view.

All 18 archive fields map to 2022 source X columns in `ARCHIVE_MAP`, including non-model fields used to verify linkage: current assets X1, assets X10, COGS X2, long-term debt X11, depreciation X3, EBIT X12, EBITDA X4, gross profit X13, inventory X5, current liabilities X14, income X6, retained earnings X15, receivables X7, total revenue X16, market value X8, total liabilities X17, net sales X9, operating expenses X18. Archive prefixes 1/2/3 are earliest/middle/latest within its three years. A unique three-year all-field numeric match is required; source status must agree. Only the archive's anchor fyear receives its supplied label. `cik` values in this archive are anonymous IDs, not actual SEC CIK numbers.

Unsupported Vietnamese bank/insurance item layouts are not substituted by superficially similar names. The adapter currently exposes common non-bank HSX mappings; rows lacking compatible items retain missing values. HNX/cash-flow files are profiled but not silently forced into this mapping. PNJ public 2020–2025 is supported through the verified HSX item codes; this is a different file from the owner's absent summary XLS.
