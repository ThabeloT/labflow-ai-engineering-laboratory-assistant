# Testing report (final)
|Layer|Result|Evidence|
|-|-|-|
|Automated (pytest)|**112/112 PASS**|`docs/test_results_table.md`, `docs/test_evidence.json`|
|Browser, actual workbook (16 steps, final code)|**16 PASS**|`docs/e2e_real_dataset_results.md`|
|Browser, public-demonstration mode (8 steps, final code)|**8 PASS**|`docs/public_mode_results.md`|
|Earlier 31-step browser regression suite (synthetic data)|30 PASS, 1 BLOCKED (live OpenAI) at commit `cda157c`; **not rerun on the final code**|`docs/manual_test_results.md`|
|Regression of earlier tests|The 43, 62, 77 and 99-test sets re-executed within the 112: PASS|`docs/regression_results.md`|
## Final stage
QA-004 coverage implemented and tested (13 tests in `tests/test_final.py`); public-demonstration safeguards (banner, uploads disabled, live AI forced off); one-click bundled sample loaders; MIT licence. A new test found a genuine edge case in the demo generator (an outstanding-maintenance report for a completed request cited no request); fixed and retested. One post-run export check initially failed because a PDF wraps a long sentence; the checker was corrected, the export was fine. The real-workbook and public-mode workflows ran once each on the final code with no step failing.
## Honest gaps
The 31-step legacy browser suite was not repeated after the last changes (the 112 automated tests include UI tests for import, reconciliation and the sample loaders, and the 16-step run covers the changed pages). Not tested: live OpenAI; browsers other than Chromium; DOCX/XLSX appearance in Word/Excel; accessibility; concurrency; a hosted deployment (none exists); a general hallucination benchmark (the verifier is rule-based); production security (not implemented).
## Preserved evidence
Earlier baselines, run logs, exports and screenshots are kept in the author's evidence archive (not part of the public repository).
