# Development workflow and impact analysis

1. Read AGENTS.md and current status. Inspect Git status if a repository exists; preserve others' changes.
2. Identify feature specs and canonical definitions. Record a small impact analysis/task for substantive work.
3. Trace data/schema/financial formulas → feature windows → preprocessing/training → registry/artifacts/thresholds → inference/explanation → UI/exports. Check forecasting separately.
4. Implement the smallest coherent change using shared services. Avoid embedding core business logic in Streamlit pages or changing academic targets implicitly.
5. Run relevant actual tests and inspect artifacts. New financial conventions require meaningful arithmetic/edge-case verification. Once relevant checks pass, repeat only for further changes or unresolved concerns.
6. Update affected specs, decisions, canonical documents and actual verification evidence in the same logical change. Reconcile spec/code disagreement by investigation, not assuming either is correct.
7. Record branch/commit/uncommitted status, results, limitations and next steps in the task/status handoff. Use a reviewable PR; no destructive Git, automatic remote push or unreviewed merge.

Contract changes: financial formula or ordered-feature changes require a new feature/schema version, regenerated processed data, retrained pipelines, updated checksums/manifests/metrics, inference compatibility checks and synchronized UI explanations. Dependency changes impacting serialized models require regeneration or exact restored versions. Source/outcome changes require renewed target/license/provenance audit before training.

Canonical ownership: assignment → requirements.md/master prompt; behavior → specs/; architecture → architecture.md; formulas → financial-formulas.md/contracts; schema → financial-schema.md; source mapping → dataset-mapping.md; selection → dataset-investigation.md/ADR-0001; protocol → machine-learning.md; metrics → actual JSON artifacts; setup → setup.md; status → project-status.md; verification → tests/XML and verification.md. Generated reports summarize artifacts rather than duplicate editable metrics.
