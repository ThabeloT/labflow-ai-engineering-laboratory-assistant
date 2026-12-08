# Architecture
Streamlit UI (app.py) over core/: importer (read, hash, version, reconcile), models (Pydantic row checks), validation (deterministic rules), ai (live OpenAI or demonstration; every output re-checked by verify), verify (deterministic, never overridden by AI), workflow (SQLite, review, audit), export (PDF/DOCX/XLSX).
Flow: import, validate, generate, verify, human review, approve, export; each step audited.

## Persistence layer (added)
`core/store.py` keeps immutable dataset versions (SQLite), preserved original uploads (`uploads/`, git-ignored), and verification snapshots linking each report to the dataset and evidence used at generation and review. `app.py` loads the active dataset from the database on every run (no session-only data). Exports use snapshots. Schema changes: `docs/database_migrations.md`.

## Import gate and report provenance (added)
`core/models.py` classifies blocking errors vs warnings; `core/store.py` refuses blocking imports and reconciliation results regardless of the UI. A draft carries its generation-time dataset version and verification results into `save_report`; `decide`, the Verification page and the Review page use the report's source version, not the active dataset.

## Dataset integration (added)
`core/dataset_map.py` holds the fixed sheet/header mapping and `parse_workbook`; `core/models.py` holds per-table ID patterns (fitted first, legacy second) and the blocking/warning split; `core/verify.py` detects IDs by pattern but decides what is *known* from the loaded dataset, and compares statuses case-insensitively; `core/store.py` normalises equivalent status spellings on read while keeping stored rows as supplied, and imports the workbook as one dataset version; `core/data.py` defines the fixed reporting date (`AS_OF`).
