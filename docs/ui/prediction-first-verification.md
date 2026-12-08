# Prediction-first verification — 2026-12-08

Follow-up numerical rerun: current automated total is 47 passing tests; the same nine browser stages passed again. Independent VNM raw/formula/pipeline/UI-export audit passed 291 comparisons with an unresolved source-card warning. See [Vietnamese numerical report](../vnm-verification-vi.md) and [full project/training guideline](../../GUIDELINE_VI.md). The 45-test figures below describe the initial prediction-first milestone.

Scope: user-requested simplification prioritizing next-year bankruptcy classification over report browsing. No change to financial formulas, source labels, feature order, fitted weights or thresholds. No retraining was performed.

Automated regression: 45 tests passed (0 failures, no skips); one pre-existing pandas/xlrd deprecation warning. Four affected AppTest cases passed again after changing model/history selectors to direct radio controls. Compile, pip dependency and all 12 model-artifact/frozen-metric checks passed. Canonical final machine evidence: experiments/verification.json and pytest-results.xml.

Real browser: scripts/playwright_prediction.py using Playwright 1.65.3 and installed Chrome 158.0.8127.108; fresh isolated headless desktop session, viewport 1440×1150. Result: PASSED, nine screenshots, no page/console errors, unchanged VNM input SHA256, successful model switch without upload. Final browser artifact: experiments/ui-prediction-first/browser-results.json. Screenshots wait for no stale elements, Streamlit notRunning, fonts and animation frames; critical result/source/comparison/model/evidence/research screens visually inspected.

Verified actual sequence:

1. Three-destination prediction landing and real file input.
2. Upload original VNM_BCTC_Tom_Tat.xls; four quarters recognized; no model score/class emitted.
3. Click explicit public annual VNM action; retain four uploaded quarters and add six known-unit source annual periods 2020–2025, not estimates.
4. Actual S5 Random Forest result: company VNM, input ratio years 2021–2025, target 2026, class 0, score 0.00016054325989229372, frozen threshold 0.4683245089210958. These are model outputs, not a verified Vietnam bankruptcy probability or observed 2026 outcome.
5. Expand six input ratios/formula/source records and compare all four algorithms on the same history. Comparison survives normal UI rerenders.
6. Choose SVM directly, without uploading again; exported JSON has model_id s5_svm, same company/input/target, class 0, score 0.0020359538856737137, frozen threshold 0.11256391329766892.
7. Open supporting annual charts, select preserved owner quarters separately, return to prediction and open academic model results.

Implementation/probe issues resolved: Unicode through a PowerShell stdin script was unsuitable, so tests run persisted UTF-8 Python files. Initial screenshots captured transient old widgets, so captures now wait for completed rendering. Restarting Streamlit ensured changed Python view modules were loaded; final controls use simple direct model/history radio choices. Earlier incomplete/failed probe runs are not counted as successful end-to-end verification.

Remaining limits: native OS file dialog was not operated (Playwright set_input_files used the real upload input); mobile and exact reference-pixel parity not claimed. Recent labeled training, publication/court dates and Vietnam external validation remain incomplete. Source-backed annual VNM statements do not create recent bankruptcy labels.
