# Contributing

Read AGENTS.md, docs/project-status.md, the affected F001–F016 specs and relevant canonical contracts before implementation. Bootstrap/setup instructions are in docs/setup.md.

Use a feature branch from the integrated main branch when working in a Git checkout. The initial workspace had no Git repository/remote. Do not discard existing work, force-push shared branches, automatically push or merge unreviewed changes. Never commit credentials, private uploads, large raw datasets or arbitrary binary artifacts. Dataset licensing/attribution is independent of application code.

Before behavior changes, identify effects on schema/formulas, field mappings, ordered features, windows, processed data, fitted artifacts, thresholds, metrics, prediction/forecast logic, UI, imports/exports, academic compliance and setup. A formula change usually requires a feature version change, regeneration and retraining; it is not a UI-only edit.

Keep code and relevant specifications in the same logical change/PR. Every behavior change updates its spec or states why the existing contract already covers it. Add proportional financial/data/model regression checks; run relevant tests and artifact verification. Do not write tests merely mirroring formatting changes. Save actual results and limitations. Update project status/task handoff before stopping substantial work.

PR checklist:

- Concrete problem and resulting behavior explained; scope follows the approved academic target.
- Affected contracts/specs/ADRs synchronized; no unrelated documentation churn.
- Relevant tests actually executed; artifact impact and verification evidence recorded.
- No fabricated data/labels/results, future-feature leakage, pre-split SMOTE or test-driven selection.
- No secrets/private financial uploads/unauthorized source data publication.
- Remaining limitations and migration/setup instructions documented.

See docs/development-workflow.md and docs/agent-prompts.md for AI onboarding. Ask for approval only for genuine scope/target changes, destructive actions or unresolved external permissions, not routine reversible implementation.
