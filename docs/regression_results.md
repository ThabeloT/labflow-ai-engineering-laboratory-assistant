# Regression results
|Stage|Tests|Result|
|-|-|-|
|Initial handover|43|43/43 PASS|
|Persistence work|62|62/62 PASS|
|Import gate + provenance|77|77/77 PASS|
|Dataset integration|99|99/99 PASS|
|**Final (QA-004, public mode, samples, licence)**|**112**|**112/112 PASS** (`docs/test_evidence.json`, `docs/test_results_table.md`)|
All 99 earlier tests were re-executed unchanged within the final run. The 13 tests added in the final stage are in `tests/test_final.py`. Each rule introduced in the dataset-integration stage was verified by disabling it and observing the new tests fail (ID patterns 10 failures; status normalisation 2; fixed date 2; QA-002 wording 1; equipment-status rule 1).
