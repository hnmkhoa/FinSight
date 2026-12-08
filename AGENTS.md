# FinSight contributor entry point

Build a local Vietnamese Streamlit financial analysis and **next-year bankruptcy** research app. Read `docs/master-project-prompt.txt`, `docs/project-status.md`, `docs/setup.md`, and the affected `specs/F*.md` before changing behavior.

Source: `src/finsight/`; presentation: `app/main.py`; reproducible commands: `scripts/`; evidence: `data/metadata/` and `experiments/`. Canonical definitions: `docs/financial-formulas.md`, `docs/financial-schema.md`, `docs/dataset-mapping.md`, `docs/machine-learning.md`. Start with `.venv/Scripts/python.exe` on this Windows checkout: the global `python` may point at a broken unrelated virtual environment.

Current owner priority (2026-12-08): **bankruptcy prediction first**, financial reports as supporting evidence. Three destinations: Dự báo phá sản, Cơ sở tài chính, Nghiên cứu mô hình. Views: `app/prediction_view.py` and `app/supporting_views.py`; orchestration/source supplementation: `src/finsight/workflow.py`. Public annual data may be added only by an explicit action, for the same ticker, without replacing owned periods or converting quarters into years. See T002 and ADR-0003.

Never invent financial data, labels, model outputs, metrics, or test results. Deterministic test fixtures are not real financial data. Preserve raw files. Do not equate delisting/distress with bankruptcy. Never shift an already next-year target again. Average-balance ratios require consecutive opening balances. Annual models reject quarterly, estimated and forecast records. Preprocessing/SMOTE fit on training only; model/threshold selection uses validation only. Report geographic, publication-time and dataset-vintage limitations.

Before changes: inspect Git status (this workspace initially has no Git repository), affected contracts and downstream artifact impact. After changes: run relevant tests, update affected specs and actual verification/status. Financial/feature contract changes require artifact regeneration and compatibility version changes. Keep code and specs in one logical change. Use feature branches/PRs when Git is initialized. No destructive Git, automatic remote push, merge, secrets or private financial uploads.

Keep `docs/project-status.md` and `tasks/T001-initial-implementation.md` resumable: changes, commands actually run, blockers and next steps. Another coding agent should bootstrap with: "Read AGENTS.md and docs/setup.md; set up FinSight and verify the core workflow."
