# Financial schema 1.0.0 and import contract

Required keys: `company_id`, integer `fiscal_year` (1900–2100). `company_name` falls back to the supplied identifier without inventing a legal name. Supported period types: annual, quarterly, ytd, ttm; defaults only apply to missing type (annual) and period (FY). Quarterly records must state Q1/Q2/Q3/Q4. Version 1 does not infer annual aggregates from quarters. Annual prediction requires FY and complete actual ratios.

Row key: company_id + fiscal_year + period_type + fiscal_period. Compatible repeated records merge complementary fields; materially conflicting values or metadata produce actionable errors. Different company IDs remain separate. Repeated sources are recorded in source_reference. File content sniffing identifies real XLS/XLSX versus HTML stored in XLS. General CSV supports UTF-8 BOM or cp1258 fallback, delimited by csv sniffing. CSV string numbers use an explicit English or Vietnamese separator convention. Genuine Excel numeric values are read numerically.

| Fields | Role |
|---|---|
| company_name, ticker, industry, exchange | Optional descriptive metadata; never guessed |
| currency | Optional for snapshot analysis; must be known and consistent for averaging/model windows; no currency conversion |
| unit_scale | Positive monetary multiplier; defaults to 1; normalized monetary values use base units and unit_scale=1 |
| current_assets, current_liabilities, inventory, total_assets, total_liabilities, equity, revenue, cost_of_goods_sold, net_income | Financial fields; individual analysis adapts to availability; six complete ratios require all applicable inputs and opening balances |
| gross_profit, retained_earnings | Optional financial fields |
| source_reference | Source filename/repository provenance |
| data_origin | actual, derived, estimated, forecasted; imports default to actual |
| `<field>__origin` | actual, derived, estimated, forecasted, missing; retained alongside each monetary value |
| period_start_date, period_end_date, publication_date | Optional user-supplied columns are preserved; source datasets do not provide verified publication dates. No strict point-in-time validation is claimed |

`Financial statements` is the input sheet in the downloadable XLSX template; `Instructions` contains field descriptions without fake rows. Generic row tables accept normalized English columns and a documented Vietnamese alias dictionary (`importers.ALIASES`). Optional JSON maps canonicalized source headings to schema fields. Example: `{"tai_san": "total_assets"}`. Canonicalization removes diacritics, converts đ to d, lowercases and uses underscores. Year-column variations require recognized financial labels in the first column and exact YYYY or nam_YYYY headings; company/currency/unit can be supplied in import options. Unknown layouts are rejected with template/mapping instructions. Import exposes skipped unrecognized sheet/table warnings.

Boundaries: 25 MB per file, XLSX uncompressed content capped at 100 MB. Uploads stay in local session memory. No arbitrary serialized model uploads. The owner's original `PNJ_BCTC_Tom_Tat.xls` remains unverified because absent; general HTML-in-XLS support is tested, but must not be described as verified PNJ-layout support.


Inspected owner summary exports: VNM has Q4-2025 and Q1/Q2/Q3-2026 income/balance tables; POM has annual 2021/2022/2024/2025 including audited header annotations. Whole-company after-tax income is mapped instead of parent-only income. Source ratio tables are excluded: their other years do not establish raw annual-statement coverage. Ticker comes from the owner-provided filename, not a guessed legal name. HTML does not declare monetary currency/scale; unit_confirmed=false and unknown currency remain until the user explicitly supplies them. Annual inference rejects unconfirmed units. Presentation may divide confirmed VND/USD base amounts into billions/millions without modifying source values.

Imports reject estimated/forecasted row or field origins so they cannot appear as actual lines. The estimation service supplies separate display series. Owner-original/reference checksums are in data/metadata/owner_inputs.json; original statement XLS files are preserved and Git-ignored rather than redistributed automatically.


Explicit public annual supplementation (2026-12-08): workflow.py matches a unique ticker, adds only missing actual annual periods from the locally acquired known-unit source, retains source_company_id/source_reference/input_source_kind, preserves uploaded quarters including unknown metadata, and never replaces an owned annual period. The added VNM annual years are separate from the owner quarterly XLS. No formula, feature-order or model-schema version changes were made.
