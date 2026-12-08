# T004: Prepare initial Git branch and commit review

Date: 2026-12-08. Status: COMPLETE for branch creation, review and staging. Scope: owner requested branch creation and review of files to commit; no commit/push requested in this step.

Initial check: git status/rev-parse confirmed no repository. Read AGENTS, status/setup/master requirements, contributor workflow and F016. No financial/feature/training behavior changes are planned.

Actions: git init -b main; git switch -c feat/finsight-initial-implementation. The current branch has no commits; the main reference will not exist as a committed branch until an initial commit exists. No remote configured. Sandbox-created .git has a different owner from the Windows user; per-command safe.directory allowed initial setup, an attempted owner correction was denied by the OS, and the exact repo path was then registered as a user-level safe.directory. No user identity or broad wildcard trust was set.

Review: expanded .gitignore for owner references, generated samples, detailed UI/audit artifacts, environment secrets and cache/build output. Added .gitattributes line-ending rules. Preserved all ignored files in place. Derived experiments/vnm-audit/summary.json from the existing actual audit (291 passed comparisons plus source warning), omitting private financial cells. Source code/formulas/features/models/thresholds and actual original data were unchanged.

User-facing review: docs/commit-preparation-vi.md lists included/excluded groups, limitations and suggested commit message. Status, initial task, guide and F016 synchronized to the new Git state.

Verification actually executed:

- Initial pytest rerun: 45 passed, two setup errors from inaccessible Windows temp directory (plus cache permission warnings). A subsequent explicit basetemp attempt found its parent missing. Created the ignored experiments/local-qa parent, then ran pytest -q --junitxml=experiments/pytest-results.xml with a fresh GUID basetemp and cache_dir beneath it: 47 passed, 0 failures/errors/skips, 8.09s, only the pre-existing xlrd deprecation warning. No application/test semantics changed to obtain the pass.
- Staged the explicit reviewed paths with git add, without -f. Secret-pattern scan inspected all 118 actual index blobs and found no matching token/private-key/URL-credential/secret-assignment signatures. Parsed staged JSON, checked UTF-8 and denied private/raw/model/reference/local-qa paths in the index. Largest staged blob is models/registry.json (~1.4 MB); total ~4.7 MB.
- Cached whitespace review found extra EOF blank lines in specs; trimmed only those and added normalized text line-ending rules. Source/financial behavior and model artifacts are unchanged.

Outcome: 118 files staged for the initial commit, with a complete file list and included/excluded groups in docs/commit-preparation-vi.md. The initial main name is not a committed branch reference yet. No commit, remote, push, merge or code license was created. Remaining broader academic/data/source-validation gaps are unchanged in project-status.md; this task does not waive them.

Next: owner reviews git diff --cached and then requests/creates the initial commit, suggested message feat: initialize FinSight bankruptcy research application. Keep Git-ignored originals/local evidence in place and never force-add them.

Owner's subsequent README request: placed a copyable Vietnamese AI bootstrap prompt on line 1, covering project knowledge, actual setup/start/verification and preservation constraints. F016/status/T001 synchronized; restaged only affected docs. No commit or runtime/model change. Checked prompt placement, referenced documentation paths and cached whitespace; did not rerun application tests for this prose-only change.

Subsequent authorized commit/push request: translated the first-line README prompt to professional English and synchronized current onboarding descriptions. The owner explicitly authorized publishing the reviewed project, while private/ignored file exclusions remain in force. Git name/email are already configured; no remote or GitHub CLI exists. Asked for the destination repository URL and continued independent local commit preparation. No account/repository/visibility was invented.
