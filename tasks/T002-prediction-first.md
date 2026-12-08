# T002: Prediction-first UI and real-browser verification

Date: 2026-12-08. Status: IMPLEMENTED_AND_VERIFIED (desktop). Related F003/F005/F012/F013/F015/F016.

Owner direction supersedes the earlier five-page analysis-first navigation: prioritize next-year bankruptcy classification; financial reports/charts are supporting evidence after or within a result. Keep bankruptcy target; do not add unvalidated credit scoring.

Impact: presentation/navigation, session contexts, explicit annual-source supplementation, UI/flow tests, source provenance and onboarding. Financial formulas, ordered feature schemas, trained models, labels and calibration are unchanged; no retraining expected. Git status checked: no initialized repository. Source VNM XLS preserved.

Plan: reduce primary navigation to prediction, financial evidence and ML research; one upload/preparation action; automatically run a compatible recommended artifact when eligible; show company/target year/class/score/input period first; expose reasons/six ratios/model comparison progressively. When VNM quarterly-only input is blocked, explicitly offer known-unit public VNM annual 2020–2025 as a separate source, preserving uploaded quarters and owner annual periods. Never silently turn quarters into annual reports.

Verified investigation before change: local vietnam_normalized.parquet contains real source-backed HSX:VNM 2020–2025 with all six complete ratios for 2021–2025; S1/S3/S5 eligible. Chrome/Playwright probe succeeded against localhost. Earlier browser screenshots captured mid-rerun stale elements; final captures must wait for script completion, no stale widgets, font/plot paint.

Completed: src/finsight/workflow.py, app/prediction_view.py and app/supporting_views.py implement the three-destination result-first flow. Service tests verify exact preservation of uploaded quarters/owned annual periods, ticker compatibility, annual-only contexts and real eligible source-backed VNM predictions. AppTest verifies automatic results, no fake output when blocked, no-reupload model switching and retained comparison. Current automated suite: 45 passed. All 12 artifacts/frozen metrics, compile and pip checks passed.

Actual Chrome/Playwright: scripts/playwright_prediction.py passed all nine stages after restarting the owned server to load updated view modules. VNM upload stayed unchanged (SHA256 in browser-results.json); explicit source action added six known-unit actual annual periods while preserving all four owner quarters. Result company VNM, input years 2021–2025, target 2026. Real JSON exports verify default Random Forest and switched SVM, not fixture predictions. Screenshot review covers result, six-ratio sources, comparison, model selection, annual charts, retained quarters and research. No page/console errors. Evidence: experiments/ui-prediction-first; walkthrough: docs/ui/prediction-first-guide.md.

No model retraining/formula/target/threshold changes were needed. Remaining external academic recent-label/geographic/timing limitations remain explicit. No clean-clone/Linux/mobile/native OS dialog or exact reference parity claim. No Git branch/commit exists, no remote push or publication. App left running at http://127.0.0.1:8501. Resume only outstanding data/validation work or new requested features; do not revert to report-first navigation.
