# Change log (post-handover)
- Baseline preserved: commits 307032f and e1b7b80; 43 tests; `failed_run_1_evidence.jsonl`; `test_evidence_history.jsonl` (append-only); `e2e_demo_log.txt`.
- This stage (documentation only, **no source code or test changes**): added `persistence_proposal.md`, `manual_test_checklist.md`, `screenshot_checklist.md`, this log, `docs/screenshots/`; rewrote `README.md` (previous README remains in Git history, commit e1b7b80).
- Regression: full pytest rerun after these changes (result recorded in `test_evidence_history.jsonl`).
- Not done (awaiting authorisation/inputs): dataset integration, persistence implementation, GitHub publication, deployment.

## Persistence and quality stage (approved by owner)
- Baseline preserved: tag `baseline-43-tests` (commit e1b7b80), `docs/baseline_v1/`.
- Added `core/migrations.py`, `core/store.py`; modified `core/workflow.py` (runs migrations), `core/importer.py` (worksheet inspection, workbook reconciliation, decision validation), `core/export.py` (snapshot-based export, dataset version in exports), `core/models.py` (log model), `app.py` (persistence, five corrections).
- New tests: `tests/test_persistence.py` (19). New browser harness: `tests_browser/`.
- New docs: database_migrations, defect_register, manual_test_results, regression_results; README, architecture, limitations, screenshot checklist updated.
- Not done (not authorised): original dataset integration, GitHub publication, deployment, PostgreSQL.

## Import gate and provenance stage (owner review findings)
- Baseline preserved: tag `baseline-62-tests-browser-28of29` (commit 6431bda), `docs/baseline_v2_62tests/` (previous results, README, limitations, user guide, testing report, screenshots, browser logs/exports).
- Code: `core/models.py` (blocking_errors, warnings), `core/store.py` (gate; generation-time version; report_source/tables_for; decide uses source version), `app.py` (blocking vs warning UI, disabled Import, generation version capture, source-aware Verification/Review), `conftest.py` (per-test table now `docs/test_results_table.md`).
- Tests: +15 (`tests/test_gate_and_provenance.py`); browser harness +MB-30, MB-31, MB-08 strengthened.
- Docs reconciled: README, limitations, testing_report, user_guide, persistence_proposal status, publishing, architecture, defect register, regression results, manual test results.
- Results: 77/77 automated; browser 30 PASS, 1 BLOCKED.

## Dataset integration stage (owner-approved A yes / B fitted / C fixed 2026-12-06 / D out of scope / E skip PDF)
- Baseline preserved: tag `handover-v3-77tests-browser-30of31` (commit b57c675); `docs/baseline_v3_77tests/` (previous results, README, limitations, user guide, testing report, screenshots, browser logs).
- Code: `core/dataset_map.py` (new), `core/models.py`, `core/verify.py` (rewritten rules, same API), `core/store.py` (canonical statuses, `import_workbook`), `core/validation.py` (case-insensitive statuses, fixed date), `core/data.py` (`AS_OF`), `app.py` (workbook import section, reporting-date captions).
- Data: `sample_data/` (original workbook byte-identical + defect-injected copy + README).
- Tests: +22 (`tests/test_dataset_integration.py`), harness `tests_browser/bt_real.mjs`; regression suite rerun.
- Docs: README rewritten for employers, limitations/testing report/user guide/architecture/defect register updated, real screenshots added.
- Not done: CSV cross-check (CSVs not supplied), operating-rules PDF review (skipped by owner), GitHub publication, deployment.

## Final stage (owner instruction: complete everything possible)
- Baseline preserved: tags up to `portfolio-rc1-99tests-real-dataset` (commit cda157c) and the evidence archive.
- Code: `core/verify.py` (limitations, coverage_findings), `core/ai.py` (public-demo switch, limitation lines, prompt, coverage in validate_output), `app.py` (public banner, bundled sample loaders, uploads disabled in public mode), `conftest.py` (evidence files only when LABFLOW_WRITE_EVIDENCE=1), `.streamlit/config.toml`, `LICENSE` (MIT), `requirements-lock.txt`.
- Tests: +13 (`tests/test_final.py`); real-workbook (16) and public-mode (8) browser runs on final code.
- Docs: README, limitations, testing report, regression results, defect register, `docs/qa_coverage.md`, `docs/deployment.md`, e2e and public-mode results.
- Not done: GitHub publication and hosting (no credentials available in the build environment); see the final report.
