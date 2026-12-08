# End-to-end browser test on the actual Phase 2 workbook (final code)

Executed in a real headless Chromium 158 (Playwright against the live Streamlit server, 1440x900). Assertions read page text, table contents, the SQLite database, stored-file hashes and the contents of downloaded PDF/DOCX/XLSX files; they do not merely check that a page renders.

Source: `sample_data/LabFlow_AI_Fictional_Operations_Dataset.xlsx` (SHA-256 `17e0c059c8e2ee497971a0f27d6ae11e4f2308cd4c8e557c4c2bb8977ce0196d`) and the defect-injected copy. Harness: `tests_browser/bt_real.mjs`.

**Result: 16 of 16 steps PASS, 0 FAIL, 0 blocked, 0 not performed.** Phases A, B and C each started a fresh server process on the same database (C is the restart check). Each phase ran once on the final code. One check in the post-run export script initially failed because the PDF wraps a long sentence across lines (checker issue, fixed by normalising whitespace; the export itself was correct).

|ID|Area|Expected|Status|Evidence / note|Manual follow-up|
|-|-|-|-|-|-|
|RW-01|Start|Fresh database starts on the synthetic seed DSV-1; 14 pages; live AI unavailable|PASS|assertions met|-|
|RW-02|Import workbook|Original workbook: 4 sheets mapped (5/6/6/6 rows), no errors or warnings, import creates DSV-2, original preserved byte-identical|PASS|assertions met|-|
|RW-03|Dashboard|Metrics computed from the imported workbook; fixed reporting date shown|PASS|assertions met|-|
|RW-04|Equipment overview|All five items with real IDs and statuses; status filter works|PASS|assertions met|-|
|RW-05|Request overview|Six requests; status filter treats "In progress" consistently|PASS|assertions met|-|
|RW-06|Logs and tasks|Six log entries and six tasks; overdue 0 at the fixed date|PASS|assertions met|-|
|RW-07|Validation|Original dataset: no findings|PASS|assertions met|-|
|RW-08|Troubleshooting report|LF-2026-001 draft: real IDs, unknowns stated, all statements Supported, saved against DSV-2|PASS|assertions met|-|
|RW-09|Maintenance summary|All-records summary: every request and task cited, all Supported; saved|PASS|assertions met|-|
|RW-10|Source verification|Draft with a wrong equipment ID, false completion and confirmed diagnosis is flagged and saved|PASS|assertions met|-|
|RW-11|Human review|Clean report approved by a named reviewer; flawed report blocked; draft rejected|PASS|assertions met|-|
|RW-12|Exports|Approved report: PDF/DOCX/XLSX; flawed draft: PDF labelled DRAFT; downloads checked by script|PASS|4 downloads; contents machine-checked (APPROVED label, reference, dataset DSV-2, reviewer, recorded limitation text, verification; flawed draft labelled DRAFT with Unsupported/Contradicted lines)|Open DOCX in Word and XLSX in Excel to confirm visual layout|
|RW-13|Audit trail|All workflow events recorded; import hash equals the original workbook; no secrets; page visits add nothing|PASS|assertions met|-|
|RW-14|Validation findings|Defect-injected workbook imports with a warning; validation reports exactly the three injected findings with severity, rule and action|PASS|assertions met|-|
|RW-15|Provenance|After the dataset changes to DSV-3 the approved report still shows its source DSV-2 and Supported results|PASS|assertions met|-|
|RW-16|Persistence|After a full server restart: DSV-3 active, approved report and audit trail present, originals intact, export still works from the stored snapshot|PASS|assertions met|-|

## Not covered
Live OpenAI generation; Firefox/Safari/mobile; DOCX/XLSX appearance in Word/Excel (contents were machine-checked, layout needs a person).
