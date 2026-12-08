# Public-demonstration mode: local verification (NOT a deployed site)

This is the configuration intended for hosting (`LABFLOW_PUBLIC_DEMO=1`), run locally with a placeholder `OPENAI_API_KEY` set to prove live AI stays off. Executed in a real headless Chromium 158 (Playwright against the live Streamlit server, 1440x900). Assertions read page text, table contents, the SQLite database, stored-file hashes and the contents of downloaded PDF/DOCX/XLSX files; they do not merely check that a page renders.

**Result: 8 of 8 steps PASS, 0 FAIL.** Phase P ran the workflow; phase Q ran after a full server restart.

|ID|Area|Expected|Status|Evidence / note|Manual follow-up|
|-|-|-|-|-|-|
|PB-01|Public mode|Disclosure banner shown; live AI unavailable even though a key is set; seed dataset DSV-1|PASS|assertions met|-|
|PB-02|Public mode import|No upload widgets; bundled sample workbook loads with one click; original preserved|PASS|assertions met|-|
|PB-03|Public mode dashboard|Metrics from the bundled workbook|PASS|assertions met|-|
|PB-04|Public mode report|LF-2026-004 troubleshooting draft states the recorded limitations; fully verified; live AI checkbox disabled|PASS|assertions met|-|
|PB-05|QA-004 in browser|A report omitting the recorded limitation is flagged for human review|PASS|assertions met|-|
|PB-06|Public mode approval|Clean report approved; report omitting limitations is still approvable only by a human (not blocked); export PDF/DOCX/XLSX|PASS|approved and exported (PDF/DOCX/XLSX); contents machine-checked|-|
|PB-07|Public mode validation|Defect-injected sample loads with one click; validation lists the three injected findings|PASS|assertions met|-|
|PB-08|Public mode restart|After a server restart the banner, DSV-3, the approved report and the audit trail persist and the export still works|PASS|assertions met|-|

This verifies the application in public mode on this machine. It does not verify a hosted deployment: no deployment has been made (see `docs/deployment.md`).
