# T003: Recheck VNM data and deliver Vietnamese project/training guideline

Date: 2026-12-08. Status: COMPLETE within actual source/software verification scope; external financial/outcome validation gaps remain. Related F003/F004/F008/F009/F012/F016.

Owner request: retest numerical correctness and whether the VNM workflow works, then write a Vietnamese guide introducing the project, directories, operation and model training. Vietnamese is explicitly authorized for this new guide; English canonical technical docs remain available.

Impact: independent verification script/tests/evidence, browser rerun and onboarding documentation. Preserve all owner/source files and model artifacts. No formula, feature-schema, threshold or training modification is planned; do not retrain solely to regenerate existing results.

Plan: independently parse owner HTML and raw source annual items, compare normalized amounts, recompute six ratios with Decimal arithmetic, check feature order and all 12 real pipelines, compare precomputed owner ratio cards as a separate source, rerun actual VNM Chrome flow and bounded regression checks, then create an accessible repo-based Vietnamese guideline with real numbers/limitations and executable commands. Record what was executed versus what is only documented.

Delivered:

- GUIDELINE_VI.md: project introduction, runnable Windows commands, three-destination UI/VNM walkthrough, directory/module roles, six financial formulas, real source roles, S1/S3/S5, 36-configuration training, train-only imbalance/preprocessing, reserved calibration/selection, artifact outputs, intentional retraining and remaining academic gaps.
- docs/vnm-verification-vi.md: actual 30-ratio table, eight cross-source ROEA/ROAA comparisons, VNM output and evidence links.
- scripts/audit_vnm.py: explicit independent raw-source mapping and Decimal formulas, accounting checks, manual feature vectors/pipeline scores, unchanged owner quarters/file, optional browser export verification. Two new source-backed integration tests use temporary output and skip if actual required private/acquired sources are unavailable.
- README/setup/status/verification and affected specs synchronized. No Git repository exists; no branch/commit/push performed.

Commands actually executed with project .venv Python:

1. scripts/playwright_prediction.py: PASSED nine stages, no console/page errors; nine refreshed screenshots and RF/SVM JSON downloads, owner SHA unchanged. Main result screenshot visually reviewed.
2. scripts/audit_vnm.py, then scripts/audit_vnm.py --browser-exports: final 291 checks pass, 30 independent annual ratios, 12 actual pipelines and two UI downloads. Strict score equality initially caught parallel RF summation rounding; the audit now uses 1e-12 numerical tolerance, without changing prediction code or artifacts.
3. scripts/verify_project.py --url http://127.0.0.1:8501: compile/pip/12 artifact-frozen-metric checks passed; 47 tests passed, no errors/failures/skips, 7.82s; one pre-existing xlrd deprecation warning; HTTP health 200 and saved current UI hash verification passed.
4. git status --short: not a Git repository, as documented. Read source/schema/model contracts and inspected actual owner HTML/annual raw records before changes.

Documentation QA: 48 local Markdown link targets across the guide, VNM report, README/setup/verification were checked and exist; UTF-8 decoding and fenced code blocks were checked. Source-derived 2025 LNST/opening/closing equity were also inspected to provide a concrete ROE calculation in the report.

Evidence: experiments/vnm-audit/audit.json, annual-ratios-verified.csv; experiments/ui-prediction-first/browser-results.json and downloaded predictions; experiments/verification.json and pytest-results.xml. The audit's status is PASSED_WITH_SOURCE_LIMITATIONS, not an unconditional financial-data audit: owner ROEA/ROAA cards differ from separately sourced canonical annual calculations. For 2025, ROEA 30.67% vs computed ROE 26.6457%; ROAA 17.65% vs computed ROA 17.3744%. Definitions/revisions/provenance remain unresolved; preserve both sources, and never use cards as a shortcut to complete annual model features.

Documented but not re-executed in this task: installing a fresh environment, re-acquiring/re-preparing data, all 36 training runs or --force replacement, Linux/independent-machine setup. Existing actual previous training remains valid; source/formula/schema/model/threshold files were preserved. Code/docs changes are local and no external uploads occurred.

Next steps: acquire recent reliable labels and independent legal/publication dates, validate Vietnamese outcomes/calibration, reconcile VNM cards against original reports/source methodology, inspect absent original PNJ if supplied, and verify clean-machine/Linux/mobile behavior when needed. Another agent should read AGENTS.md, docs/setup.md, GUIDELINE_VI.md and docs/project-status.md; do not repeat model training for this documentation/audit-only follow-up.
