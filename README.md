# LabFlow AI - AI-Assisted Engineering Laboratory Operations

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A working portfolio application that shows how AI, deterministic validation and human review can make laboratory maintenance reporting more reliable. It runs on a **fictional** organisation (Apex Engineering Laboratory Services) and a fictional dataset; it does not connect to equipment, perform maintenance or send email.

![Executive dashboard on the imported dataset](docs/screenshots/01-dashboard.png)

## The problem
Maintenance reports go wrong in predictable ways: equipment IDs are mistyped, open tasks are described as complete, unsupported diagnoses and repairs creep in, and nobody can later say which data a report was based on. LabFlow AI addresses this by (1) validating imported records, (2) drafting reports from only the relevant records, (3) **checking every statement against the source records with deterministic rules** that an AI cannot override, and (4) requiring an explicit, named human decision before a report counts as approved.

## Features
- **Workbook import:** reads the four operational sheets of the Phase 2 workbook (Equipment Register, Maintenance Requests, Maintenance Log, Task Tracker) through a fixed header mapping; also single-table CSV/Excel import and CSV-versus-Excel reconciliation with an explicit decision for every discrepancy.
- **Import gate:** blocking errors (missing key column, invalid or duplicate identifiers, empty file) disable import and are refused in the data layer; warnings (blank values, unknown statuses) are shown separately.
- **Validation:** missing/unknown references, duplicates, status conflicts, missing due dates, with severity, rule, recommended action and review status.
- **Overview pages:** dashboard (metrics computed from the data), equipment register, requests, logs, task tracker with filters; overdue is calculated against a **fixed reporting date, 2026-12-06**.
- **Reports:** troubleshooting, maintenance summary, outstanding maintenance, management summary, technical email draft. Each draft stays tied to the dataset version it was generated against.
- **Source verification:** Supported / Partially Supported / Unsupported / Contradicted / Requires Human Review; approval is blocked for unsupported or contradicted claims.
- **Human review** (approve / reject / return) with reviewer ID and comment; **PDF, DOCX and Excel export** (drafts are labelled DRAFT; approved exports show the review outcome and source dataset version).
- **Persistence and audit:** versioned datasets, original uploads stored once with SHA-256, reports, verification snapshots and an audit trail survive restarts (local SQLite).

## Architecture overview
Streamlit UI (`app.py`) over `core/`: `dataset_map` (workbook mapping), `importer`/`models` (parsing, ID formats, blocking vs warning), `validation` (deterministic rules), `ai` (live OpenAI or demonstration generator), `verify` (deterministic verifier; known IDs come from the loaded dataset), `store` (dataset versions, uploads, snapshots), `workflow` (SQLite, review, audit), `export` (PDF/DOCX/XLSX), `migrations`. See `docs/architecture.md`.

## Example demonstration workflow (about 5 minutes)
1. `streamlit run app.py`; the app starts on a small synthetic seed. Open **Data Import** and click **Load bundled sample workbook** (or upload `sample_data/LabFlow_AI_Fictional_Operations_Dataset.xlsx` under *Import the LabFlow Phase 2 workbook*, review the preview and import).
   ![Workbook import preview](docs/screenshots/02-workbook-import-preview.png)
2. Browse the **Dashboard**, **Equipment Register**, **Maintenance Requests** (filter by status), **Maintenance Logs** and **Task Tracker**.
   ![Requests filtered by status](docs/screenshots/03-requests-filtered.png)
3. **Troubleshooting Assistant**: choose request `LF-2026-001`, generate, and read the draft and its verification table; save it for review. Unknowns are stated, not invented ("Root cause has not yet been established.").
   ![Troubleshooting draft with verification](docs/screenshots/04-troubleshooting-draft-verified.png)
4. In **AI Report Generator**, edit a draft to add false statements (a wrong equipment ID, a false completion, a confirmed diagnosis): the verifier flags them.
   ![Unsupported and contradicted claims flagged](docs/screenshots/05-unsupported-claims-flagged.png)
5. **Human Review and Approval**: enter a reviewer ID; the flawed report cannot be approved, the clean one can.
   ![Approval blocked](docs/screenshots/06-approval-blocked.png) ![Approved by reviewer](docs/screenshots/07-approved-by-reviewer.png)
6. **Report Archive**: export PDF, DOCX or Excel.
   ![Approved PDF export](docs/screenshots/11-approved-pdf-export.png)
7. Click **Load bundled defect-injected workbook** (three injected defects) and open **Data Validation**.
   ![Validation findings](docs/screenshots/08-validation-findings.png)
8. **Report Verification** shows an earlier approved report still tied to the dataset version it came from; **Audit Trail** records every step.
   ![Report source version](docs/screenshots/09-report-source-version.png) ![Audit trail](docs/screenshots/10-audit-trail.png)

## Install and run
Requires Python 3.12 (tested with 3.12.3 and the versions in `requirements-lock.txt`).

    git clone https://github.com/ThabeloT/labflow-ai-engineering-laboratory-assistant.git
    cd labflow-ai-engineering-laboratory-assistant
    python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env          # optional: add your own OPENAI_API_KEY (live AI is untested)
    streamlit run app.py          # opens http://localhost:8501
    pytest                        # run from the project root

The SQLite database (`labflow.db`) and original uploads (`uploads/`) are created on first use and are git-ignored. Public-demonstration mode (uploads disabled, live AI forced off): `LABFLOW_PUBLIC_DEMO=1 streamlit run app.py`. Hosting guide: `docs/deployment.md` (no hosted instance exists yet).

## How the AI integration works
Only the records relevant to the chosen scope are sent to the model, with a system prompt forbidding invented diagnoses, repairs, measurements or completions and requiring "Not recorded in the available source information." for gaps. The key is read from `OPENAI_API_KEY` (never committed); model via `OPENAI_MODEL` (default `gpt-4o-mini`). Output is never trusted: every line is checked by the deterministic verifier. Without a key, live generation is disabled and a clearly labelled **Demonstration mode** (template text built from the records) is used; it is never presented as live AI.

## Dataset QA coverage
The workbook's QA cases are covered as follows: QA-001, 002, 003, 004, 005 and 008 are covered by deterministic checks; QA-006 and QA-007 are out of scope by decision. QA-004 (omitted source limitation / missing traceability) is a report-level check that flags for human review; see `docs/qa_coverage.md`.

## Testing evidence (all executed)
- **112 automated tests, 112 PASS** (`docs/test_results_table.md`, `docs/regression_results.md`). Earlier 43-, 62-, 77- and 99-test baselines were kept in the author's evidence archive.
- **16-step browser test on the actual workbook, 16 PASS** (`docs/e2e_real_dataset_results.md`): import, validation, overview pages, troubleshooting and summary reports, source verification, human approval, PDF/DOCX/XLSX exports (contents checked), persistence across a server restart, audit trail.
- **8-step browser test in public-demonstration mode, 8 PASS** (`docs/public_mode_results.md`): disclosure banner, uploads disabled, live AI off with a key present, workflow, restart.
- An earlier 31-step browser regression suite (30 PASS, 1 BLOCKED: live OpenAI) was last run before the final changes and was not repeated; see `docs/testing_report.md`.
- Defects and fixes: `docs/defect_register.md`. Screenshots are real captures from these runs.

## Limitations (explicit)
- **Live OpenAI generation has never been run against the real API**; tests use a fake model.
- **The verifier is rule-based, not a general hallucination detector.** It catches the tested patterns (wrong or unknown IDs, false completion, unsupported diagnosis or repair, status misstatements); other wording can pass or fall to human review. It checks one kind of omission (a recorded limitation or missing request citation, flagged for human review, matched on the recorded wording) but not report structure or fact/hypothesis separation (QA-006 and QA-007 are out of scope).
- **No authentication or access control; production security is not implemented.** Reviewer IDs are self-entered; SQLite and uploads are unencrypted; single user; no compliance claims.
- Reports use equipment, request and task records; maintenance-log entries are displayed but not yet used in report text or verification.
- DOCX/XLSX exports were checked by content, not visually in Word/Excel. Browser testing covered Chromium only.
- ID formats are fitted to this dataset (the old demo formats are also accepted); the dataset's operating-rules PDF and CSV files were not available and were not reviewed.
- Local storage only. Any hosted copy shares one dataset among all visitors, has no authentication and ephemeral storage; no hosted instance exists yet. See `docs/limitations.md` and `docs/deployment.md`.

## Licence
MIT; see `LICENSE`.
