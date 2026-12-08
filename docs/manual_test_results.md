> The run logs, exports and screenshots for this regression run are kept in the author's separate evidence archive (not part of this repository).

# Browser regression suite (31 steps, synthetic data) - rerun after dataset integration

Executed in a real headless Chromium 158 (Playwright against the live Streamlit server, 1440x900). Assertions read page text, table contents, the SQLite database, stored-file hashes and the contents of downloaded PDF/DOCX/XLSX files; they do not merely check that a page renders.

This is the earlier suite rerun unchanged against the integrated code: **30 PASS, 1 BLOCKED, 0 FAIL**. MB-29 (live OpenAI) is blocked: no API key and no authorisation to incur cost. The previous run is preserved in `docs/baseline_v3_77tests/`. Screenshots: `docs/screenshots/regression_synthetic/`. Logs: `docs/browser_test_runs/`.

|ID|Area|Expected|Status|Evidence / note|Manual follow-up|Screenshot|
|-|-|-|-|-|-|-|
|MB-01|Navigation|14 sidebar pages; synthetic dataset DSV-1; live AI unavailable|PASS|assertions met|-|MB-01.png|
|MB-02|Navigation|Every page opens with its title, no exception, and visiting creates no audit events|PASS|14 pages, audit events unchanged at 1|-|MB-02.png|
|MB-03|Dashboard|Metrics match the data|PASS|assertions met|-|MB-03.png|
|MB-04|Registers|Filters work on equipment, requests and tasks; no audit events|PASS|assertions met|-|MB-04.png|
|MB-05|Logs|Two synthetic log entries shown|PASS|assertions met|-|MB-05.png|
|MB-06|CSV upload|Preview, types, import creates DSV-2, original file preserved byte-identical, one IMPORT audit event|PASS|assertions met|-|MB-06.png|
|MB-07|Worksheet selection|Worksheet selector lists all sheets; choosing a sheet changes the preview|PASS|assertions met|-|MB-07.png|
|MB-08|Import gate|Invalid ID is a BLOCKING error: message and row shown, Import disabled, nothing created|PASS|assertions met|-|MB-08.png|
|MB-09|Rejections|.txt blocked; >5 MB and corrupt .xlsx rejected, logged once each, never stored; no crash|PASS|assertions met|-|MB-09.png|
|MB-10|Hash|Stored SHA-256 equals independent sha256 of the file and appears in the Audit Trail|PASS|hash visible in UI and matches|-|MB-10.png|
|MB-11|Reconcile|Identical CSV and workbook: all sheets listed, 0 discrepancies, no Apply button|PASS|assertions met|-|MB-11.png|
|MB-12|Reconcile|Multi-sheet: all 3 sheets inspected; requests 2 and equipment 1 discrepancies listed|PASS|assertions met|-|MB-12.png|
|MB-13|Reconcile|Decisions start unselected; Apply disabled until every one is chosen; result loaded as new active dataset DSV-3; sources preserved|PASS|assertions met|-|MB-13.png|
|MB-14|Validation|Findings with required fields; severity filter; filter adds no audit event; button adds exactly one|PASS|assertions met|-|MB-14.png|
|MB-15|Generation|Four report types generate labelled Demonstration drafts with verification table; live AI disabled|PASS|assertions met|-|MB-15.png|
|MB-16|Verification|Edited draft with a false completion claim is flagged Contradicted|PASS|assertions met|-|MB-16.png|
|MB-17|Save drafts|Four drafts saved as Pending Review with generation snapshots against DSV-3|PASS|assertions met|-|MB-17.png|
|MB-18|Troubleshooting|Unknowns stated explicitly|PASS|assertions met|-|MB-18.png|
|MB-19|Verification page|Flawed report shows Unsupported EQ-009 and stored snapshots|PASS|assertions met|-|MB-19.png|
|MB-20|Review|Approve with blank reviewer is refused|PASS|assertions met|-|MB-20.png|
|MB-21|Review|Approval of report with unsupported claim is blocked, no review snapshot|PASS|assertions met|-|MB-21.png|
|MB-22|Approval|Clean report approved with reviewer ID, comment, review snapshot at DSV-3|PASS|assertions met|-|MB-22.png|
|MB-23|Review|Reject and return-for-correction recorded|PASS|assertions met|-|MB-23.png|
|MB-24|Export (draft)|PDF/DOCX/XLSX download for a non-approved report, labelled DRAFT|PASS|3 downloads; PDF/DOCX/XLSX contents machine-checked|Open DOCX in Word and XLSX in Excel to confirm visual layout|MB-24.png|
|MB-25|Export (approved)|PDF/DOCX/XLSX download for the approved report with APPROVED header, reference, dataset version, reviewer|PASS|3 downloads; PDF/DOCX/XLSX contents machine-checked|Open DOCX in Word and XLSX in Excel to confirm visual layout|MB-25.png|
|MB-26|Archive|Status filter works|PASS|assertions met|-|MB-26.png|
|MB-27|Audit|Trail contains the workflow events, newest first, no secrets|PASS|assertions met|-|MB-27.png|
|MB-28|Restart|After a full server restart: dataset DSV-3, reports, decisions, audit and original files persist|PASS|approved report exported after restart from stored snapshot|-|MB-28.png|
|MB-29|Live AI|Live generation with a real key|BLOCKED|No API key configured and no authorisation to incur cost; live path untested. Disabled-state verified in MB-01/15.|Owner to run once with own key if desired|MB-29.png|
|MB-30|Import gate|Duplicate IDs and a missing key column are blocking; a warning-only file is allowed; blocked files create no version, no stored file, no audit event|PASS|assertions met|-|MB-30.png|
|MB-31|Report provenance|Draft generated at DSV-3 stays tied to DSV-3 after the dataset becomes DSV-4; stale-source warning shown; review verifies against DSV-3|PASS|assertions met|-|MB-31.png|
