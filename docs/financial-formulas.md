# Financial formulas, schema 1.0.0

Canonical implementation: `src/finsight/financial.py`; labels/formulas/tooltips: `contracts.METRICS`. UI percentages are presentation conversions only; stored ROA/ROE features are fractions.

| Feature | Definition | Unit and limitations |
|---|---|---|
| current_ratio | current_assets / current_liabilities | times; denominator must be positive |
| quick_ratio | (current_assets − inventory) / current_liabilities | times; simplified definition does not exclude prepaid expenses; inventory must be nonnegative |
| inventory_turnover | cost_of_goods_sold / ((opening_inventory + closing_inventory) / 2) | annual turns; positive average nonnegative inventories; cost must be nonnegative |
| roe | net_income / ((opening_equity + closing_equity) / 2) | fraction; no zero or sign-crossing denominator; same-sign negative equity retained with warning |
| roa | net_income / ((opening_total_assets + closing_total_assets) / 2) | fraction; positive average of nonnegative balances |
| debt_to_equity | total_liabilities / closing_equity | times; **total liabilities**, not interest-bearing debt; negative equity does not mean low leverage |

Average balances require the same company, consecutive annual years, known equal currency and actual/derived opening balances. Unit scales are normalized before averaging. Annual ratios are never built by treating quarterly/YTD/TTM records as annual statements. Balance snapshot ratios may still be displayed for quarterly periods, while annual ROA/ROE/turnover remain unavailable.

Missing inputs, zero/invalid denominators, incompatible periods and nonfinite values yield missing ratios with calculation notes, never arbitrary zero. Missing opening years are not replaced by ending balances. Negative cost conventions are not automatically inverted in generic uploads; the source-specific Vietnamese adapter converts a negative expense only after verifying revenue + expense = gross profit within 1%. Equity may be derived from assets − total liabilities only when missing; a supplied actual equity is never overwritten. Accounting identity discrepancies exceeding 1% of absolute assets (minimum absolute tolerance 1 unit) are reported without silently repairing actual data.

No universal financial health thresholds are assumed without industry context. Negative equity, nonpositive profit and high leverage are financial observations, not bankruptcy labels. Changing a formula requires a feature version bump, regenerated features, retrained models, updated manifests, tests/specs and documented impact.
