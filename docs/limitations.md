# Known limitations (current)
## AI and verification
- **Live OpenAI generation is untested** against the real API (no key; no authorisation to incur cost). Tests use a fake model. Demonstration mode is labelled and never presented as live AI.
- **The verifier is rule-based, not a general hallucination detector.** Covered: unknown equipment/request/task IDs, false completion claims, request/task/equipment status misstatements, confirmed-diagnosis wording ("root cause is", "failure confirmed", ...), unsupported repair/receipt claims. QA-004 (omitted source limitation, or equipment cited without a request ID) is covered by a report-level check that flags for human review and matches the recorded wording; a reworded limitation is flagged for a human, and gaps phrased outside the marker list are not recognised. Not covered, by decision: mandatory report sections (QA-006) and separation of facts from hypotheses (QA-007). Any other wording without a rule can pass or fall to human review. Such statements can pass or fall to human review.
- Verification uses the report's source dataset only; facts not in the records cannot be validated. Maintenance-log entries are shown but not used in report text or verification.
## Security and operation
- **No authentication, authorisation or per-user separation; production security is not implemented.** Reviewer IDs are self-entered. Database and stored uploads are unencrypted; no automatic backups. No compliance or certification claims.
- Local SQLite plus files: single user. A hosted copy (see `docs/deployment.md`) has no authentication, shares one dataset, report set and audit trail among all visitors, and uses ephemeral unencrypted storage. Public-demonstration mode disables uploads and forces live AI off. Use fictional data only.
- No hosted instance has been deployed; the public-mode configuration was verified locally only.
## Data
- Fictional data only. Identifier formats are fitted to the Phase 2 workbook (equipment `AAA-nnn`, requests `LF-yyyy-nnn`, tasks `TASK-nnn`, logs `LOG-nnn`); the earlier synthetic-demo formats (`EQ-n`, `MR-n`, `T-n`, `L-n`) are also accepted so the baseline tests and seed data stay valid.
- Statuses are compared case-insensitively ("In progress" = "In Progress"); stored rows keep the values as supplied. Equipment status is a plain label. "Next Service / Review" is free text.
- Overdue uses the fixed reporting date 2026-12-06 (override with `LABFLOW_AS_OF`).
- The workbook is the only dataset source integrated. The CSV files and the operating-rules PDF were not supplied/reviewed. QA Test Cases and Email Scenarios sheets are not imported (used to design tests).
- Importing replaces whole tables as a new version; no row-level merge. Replacing the workbook in the reconcile panel clears the CSV uploaders (Streamlit behaviour).
## Testing
- Browser tests used headless Chromium only; DOCX/XLSX layout in Word/Excel not visually checked; no accessibility or concurrency testing.
