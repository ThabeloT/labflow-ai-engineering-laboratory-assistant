# Database migrations
Mechanism: `core/migrations.py`, run on every `workflow.conn()`; applied versions are recorded in `schema_migrations`. Migrations are additive: existing tables and rows are never altered or dropped (verified by `test_legacy_db_upgrades_without_data_loss`).
| Version | Change |
|-|-|
| 1 | Baseline (already existing): `audit`, `reports`, `imports`. Recorded only. |
| 2 | New tables: `dataset_versions` (immutable version, reason, source run, parent), `dataset_tables` (per-version table contents as JSON with SHA-256), `app_state` (active version pointer), `uploaded_files` (original file metadata and stored path), `report_snapshots` (verification results, dataset version and report-body hash at generation and at review). |
Behaviour: first start seeds version DSV-1 from synthetic data. Each import or reconciliation creates a new version (never overwrites). Original files are written once to `uploads/` (exclusive create, read-only, SHA-256 re-checked on read). Approved-report exports use the stored review snapshot, and refuse if the report body no longer matches its snapshot hash.
Legacy: `core/importer.record()` (version counted from imports) is retained for backwards compatibility and tests but is no longer used by the app.
Rollback: restore a backup copy of the `.db` file; the old tables are unchanged, so a pre-migration copy also remains valid.
