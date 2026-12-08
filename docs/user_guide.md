# User guide
Start: `streamlit run app.py`. The first run seeds fictional data as dataset version DSV-1; the sidebar always shows the active dataset version and live-AI status.
1. **Data Import - workbook.** Upload the Phase 2 workbook under *Import the LabFlow Phase 2 workbook*: the four operational sheets are mapped by a fixed header mapping and imported together as one new dataset version; a missing sheet/header is reported by name; identifier errors block the import. `sample_data/` holds the original workbook and a defect-injected copy for demonstrating validation.
1b. **Data Import - single table.** Choose the table, upload CSV or Excel (max 5 MB, pick a worksheet). Read the preview, then the messages: red *blocking errors* (missing/invalid/duplicate identifiers, empty file) disable Import until corrected; yellow *warnings* do not block. Import creates a new dataset version and keeps the original file unmodified.
2. **Reconcile** (same page). Upload the workbook (all worksheets are listed), then a CSV per table; choose the matching worksheet and key column; choose a decision for every discrepancy (a = CSV value, b = Excel value, or keep/drop a row). Apply stays disabled until all are chosen and creates a new active version. Replacing the workbook clears the CSVs; re-upload them.
3. **Data Validation.** Findings by severity (viewing/filtering is not logged). Use *Record validation run* to log a run.
4. **AI Report Generator / Troubleshooting Assistant.** Generate a draft (Demonstration mode unless a key is configured). The draft is verified against, and stays tied to, the dataset version shown at generation; a warning appears if the active dataset changes before you save. Save submits it for review.
5. **Report Verification / Human Review.** Statements are checked against the report's source dataset. Enter your reviewer ID and approve, reject or return; approval is blocked for unsupported or contradicted claims.
6. **Report Archive.** Export PDF, DOCX or XLSX. Unapproved reports are labelled DRAFT; approved exports show the review outcome and dataset version.
7. **Audit Trail.** Explicit actions, imports, dataset versions and preserved original files.
Data, reports and the audit trail persist between restarts (`labflow.db`, `uploads/`; both git-ignored).

Notes: overdue uses the fixed reporting date 2026-12-06 (shown on the Dashboard and Task Tracker). Statuses such as "In progress" and "In Progress" are treated as the same. The sidebar shows the active dataset version and where it came from.
