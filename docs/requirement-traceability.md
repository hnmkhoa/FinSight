# Requirement traceability

Statuses describe actual evidence, not blanket release acceptance. Baseline: master-project-prompt.txt and requirements.md. No instructor approval is assumed.

| Requirement | Status | Evidence / remaining gap |
|---|---|---|
| Listed-company balance/income data and Vietnam First | COMPLETED | Actual Vietnam Parquet profiles, US snapshots/archive, license/provenance, ADR-0001; F001/F002 |
| Labeled training coverage 2021–2025 | NOT_COMPLETED | US data end 2018; recent unlabeled PNJ supports analysis only |
| Accept older data as satisfying academic recent-year criterion | REQUIRES_INSTRUCTOR_APPROVAL | Technical fallback authorization does not waive original assignment |
| Six consistent mandatory ratios | COMPLETED | Shared calculator, formula/tooltips, arithmetic and edge tests; F004 |
| Next-year bankruptcy target, one-year horizon | PARTIALLY_COMPLETED | Explicit author-labelled anchors, no double shift/lifetime-status targets; independent filing-date evidence missing |
| SVM | COMPLETED | Real bounded RBF experiments under all three strategies/imbalance methods |
| Neural Network | COMPLETED | Real MLP experiments, including actual sample_weight under sklearn 1.8 |
| Ensemble Learning | COMPLETED | Real Random Forest runs, fitted artifacts and metrics |
| Imbalanced learning | COMPLETED | 36 configurations, train-only SMOTE, documented class/sample weights; F009 |
| Temporal evaluation and actual metrics | COMPLETED | Verified archive chronology, company disjointness, held-out calibration/selection, frozen test; F010 |
| Strict point-in-time availability/filing cutoff | NOT_COMPLETED | Publication/event dates unavailable; retrospective proxy disclosed |
| S1/S3/S5 feature contracts | COMPLETED | 4319/3638/2871 eligible samples; 6/18/30 ordered features; tests; F008 |
| Fair model/strategy comparison | COMPLETED | Same cohorts per strategy and 1557 common test pairs; matched_cohort.json |
| Registry and reproducible inference | COMPLETED | 12 full bundles; hash/schema/order/path/version checks and metric verification; F011/F012 |
| CSV, binary XLS/XLSX, HTML-XLS | COMPLETED | Fixtures and original VNM/POM imports; mapping/gaps/quarter/equity tests; F003 |
| Original PNJ_BCTC_Tom_Tat.xls | NOT_COMPLETED | Absent; public PNJ CSV is separate, not claimed equivalent |
| Historical charts, actual/estimated distinction, tooltips | COMPLETED | Shared contracts, separate display series and AppTest; F005/F006 |
| One-year ratio forecasts and historical MAE | COMPLETED | Linear Regression and actual PNJ rolling-origin evidence; F007 |
| Explainability | COMPLETED | Real local sensitivity, separate LR logit/RF global statistics; F013 |
| Historical prediction functionality | COMPLETED | 20 deterministic independent-test demonstrations, all 12 models; F014 |
| Verified Vietnamese legal outcome cases | NOT_COMPLETED | POM weakness/VNM reports are not bankruptcy labels; no proxy outcomes assigned |
| Current owner-directed prediction-first UI/core workflow | COMPLETED | Three destinations, actual result first, source-linked ratios; 45 tests plus nine-step desktop Chrome VNM upload/prediction workflow and screenshots; mobile/native OS dialogs not claimed; F015 |
| Loading slogans reflect real work | COMPLETED | Central pool, exclude previous slogan, no fake delay/progress |
| Setup/specs/onboarding/project memory | COMPLETED | AGENTS, lock, scripts, F001–F016, ADRs/task/status; Windows idempotent setup executed |
| Independent clean clone/Linux verification | NOT_COMPLETED | Documented but not executed |

Overall: functional research implementation with explicit acceptance gaps. **The academic project is not fully compliant.**
