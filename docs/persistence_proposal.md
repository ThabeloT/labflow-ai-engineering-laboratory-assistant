# Persistent storage: assessment and proposal
**Status: Option A was approved and implemented (see `docs/database_migrations.md`). This document is retained as the original assessment; sections 1-2 describe the state BEFORE implementation. Public hosting options B-D remain deferred.**

## 1. What persists today (code review of app.py / core/workflow.py)
| Item | Stored where | Survives restart? |
|---|---|---|
| Audit events, reports, review decisions, import metadata (run ID, version, SHA-256) | SQLite file (`labflow.db`, or `LABFLOW_DB`) | Yes, on a machine with a persistent disk |
| Imported equipment / requests / tasks tables | Streamlit `session_state` only | **No**: lost on restart, and not shared between browser tabs |
| Maintenance log table | `session_state` only | **No** |
| Original uploaded files | Not stored (only name, size, SHA-256) | **No**: this does not yet meet the "preserve original uploaded files" requirement |
| Verification results | Recomputed on demand, not stored | n/a |

**Integrity risk found:** a report approved against imported data is re-verified at export time against whatever data is loaded. After a restart that is the synthetic data, so the approved report's verification summary could differ from what the reviewer saw. Approval should be tied to a stored snapshot.

## 2. SQLite limitations (local and public hosting)
Single file, single writer; no user authentication or row-level access; file lost on ephemeral hosts (for example free tiers whose filesystem resets on redeploy or sleep); no automatic backup; anyone who can use a public instance can write to it.

## 3. Options
| Option | Pros | Cons |
|---|---|---|
| A. Keep SQLite, extend schema (local use) | No new dependency; simplest; fits a local demo | Not durable on ephemeral public hosts |
| B. SQLite on a host persistent volume | Minimal code change | Needs a paid or volume-capable host; single instance only; backups are manual |
| C. Managed PostgreSQL (via SQLAlchemy) | Durable, concurrent, backups, suitable for multi-user | Adds a service, credentials and a data-access layer; more setup and cost |
| D. Public demo with synthetic data only, no writes kept | Safest for a portfolio; no stored visitor uploads | Persistence not demonstrated publicly |

## 4. Recommendation (for approval)
1. **Now (local):** Option A. Add tables `dataset_versions(version_id, run_id, table_name, created, is_active)`, `dataset_rows(version_id, table_name, row_json)` or one table per entity, `uploaded_files(run_id, filename, sha256, content BLOB)`, and `verification_snapshots(report_id, stage, result_json, created)`. Load the latest active dataset at startup; keep every earlier version (no overwriting). Store a verification snapshot at generation and at review, and export from the snapshot.
2. **Public hosting:** publish with **Option D** (synthetic data, clearly labelled, uploads disabled or discarded). If persistence must be shown publicly, use **Option C** with secrets in the host's secret store, and add authentication first.
3. Keep SQL behind `core/workflow.py` so a later move to PostgreSQL touches one module.

## 5. If approved: implementation and verification plan
Back up `labflow.db`; add migrations as new tables only (existing tables untouched); add tests for restart persistence, dataset version history, original-file byte-for-byte retrieval (hash match), and snapshot-based export; rerun all 43 existing tests as regression; record changes in `docs/change_log.md`.

## 6. Decisions requested from the reviewer
(a) Approve Option A now? (b) Store uploaded file bytes inside SQLite or in an `uploads/` folder (git-ignored)? (c) Public deployment: Option D or C?
