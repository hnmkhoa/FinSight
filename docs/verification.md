# Current verification update, 2026-12-08

Latest numerical/onboarding follow-up: **47 tests passed, 0 failures/errors/skips**, 7.82 seconds, with the existing xlrd deprecation warning. Compile, pip dependency, all 12 artifact/frozen-metric checks and HTTP 200 passed. Real nine-stage Chrome VNM verification was rerun successfully with no page/console errors. `scripts/audit_vnm.py --browser-exports` passed 291 source/formula/feature/pipeline/export comparisons (30 annual ratios, 12 pipelines, two UI exports), status PASSED_WITH_SOURCE_LIMITATIONS. Owner precomputed ROEA/ROAA differ from the separate public annual calculations; this unresolved source discrepancy is explicitly retained. See [Vietnamese VNM report](vnm-verification-vi.md), [audit JSON](../experiments/vnm-audit/audit.json) and [project/training guideline](../GUIDELINE_VI.md). New tests/test_vnm_audit.py uses actual sources and a temporary output directory; no raw/model/formula/threshold changes or retraining occurred.

Current prediction-first UI: 45 automated tests passed; affected AppTest cases passed after direct-radio control changes. Real Chrome/Playwright VNM upload, blocked quarterly state, explicit annual source addition, actual 2026 prediction, model switching without upload, ratio/source evidence, preserved quarters and research results passed in nine recorded steps. Nine screenshots reviewed; no page/console errors; original VNM checksum unchanged. See ui/prediction-first-verification.md and experiments/ui-prediction-first/browser-results.json. Latest bounded verification is recorded in experiments/verification.json. Earlier unavailable-browser notes below refer to the original 2026-12-07 milestone and are superseded for current desktop QA; mobile/native OS dialogs remain outside the check.

---

# Actual verification, 2026-12-07

Final recorded run: `python scripts/verify_project.py --url http://127.0.0.1:8501`. Canonical machine-readable evidence: `experiments/verification.json` and `experiments/pytest-results.xml`.

- **40 passed, 0 failures, 0 errors, 0 skipped** in 7.20 seconds on Windows CPython 3.14.6. One pandas warning notes future deprecation of the currently working xlrd reader.
- `python -m compileall -q src app scripts`: exit 0.
- `python -m pip check`: exit 0, no broken requirements.
- `python scripts/evaluate_models.py`: exit 0; all 12 artifact hashes/dependency/schema contracts and frozen test metrics verified.
- Running Streamlit HTTP health at `http://127.0.0.1:8501/_stcore/health`: 200, body `ok`.
- A new local venv was installed, public data actually acquired/profiled, 36 configurations trained, 12 selected pipelines saved, 20 historical cases run and actual reports generated. Repeat `scripts/setup.ps1` exited 0 and verified/skipped existing model training rather than retraining.

Financial/data tests cover six arithmetic formulas, missing opening balances, zero/nonfinite inputs, negative and sign-changing equity, nonconsecutive periods, currency consistency, unit normalization, actual/derived provenance, compatible/conflicting duplicates and complementary-field equity derivation. Import tests exercise CSV, genuine binary XLS, XLSX, HTML-XLS, Vietnamese separators, year columns, missing metadata, unsupported formats, empty templates and rejecting estimated imports.

Owner-original tests inspect POM annual 2021/2022/2024/2025 and VNM Q4-2025 through Q3-2026. They preserve checksums, map whole-company income, exclude supplied ratio tables from annual coverage, retain unknown monetary metadata and reject invalid annual predictions. Source original files are not synthetic fixtures and are not redistributed automatically. Their figures remain owner-provided reports, not independently verified company facts/outcomes.

Feature/model tests verify 6/18/30 ordering, shared training/inference construction, company separation, complete actual years, estimated-input rejection, train-only preprocessing/SMOTE behavior, registry path/hash/schema rejection, real PNJ prediction reproducibility and independence from later financial records. Trend tests verify interpolation/backcasting preserve actuals and one-year forecasts obey one/two/three-point rules. Real forecast values/MAE are retained separately in experiments/forecast_validation.json.

Streamlit AppTest opens all five pages, checks missing-data states, imports public PNJ through the app action, proceeds to overview/ratio charts, toggles estimated display, runs real artifact prediction and comparison, and renders research tabs. It also renders owner VNM/POM and checks unavailable predictions. Backend upload-format parsing and UI state transitions were tested; native browser file-selection/upload interaction was not.

Four reference PNGs were visually inspected with the image tool. A CUA browser opening attempt returned **"The browser access host is unavailable"**. No app screenshot/pixel, tooltip hover, mobile layout or native file-dialog check passed/was executed. This limitation is independent of successful AppTest/HTTP verification. No independent clean-machine clone or Linux setup was executed. No Git diff/commit checks were possible because the workspace has no initialized Git repository.
