# QA test-case coverage (dataset sheet "QA Test Cases")
| QA case | Intent | Status | How it is covered | Evidence |
|-|-|-|-|-|
| QA-001 Valid report | Pass | Covered | Statements citing known IDs verify as Supported | `test_verifier_known_ids_come_from_dataset`, RW-08 |
| QA-002 Unsupported diagnosis | Fail | Covered | Confirmed-diagnosis wording ("root cause is", "failure confirmed", ...) -> Unsupported | same, RW-10 |
| QA-003 Wrong equipment ID | Fail | Covered | IDs not in the loaded dataset -> Unsupported | same, RW-10 |
| **QA-004 Missing traceability / omitted limitation** | Fail | **Covered (report-level check)** | A cited request whose source records an information gap (initial observations, task blockers) must state it; equipment cited with no request ID is flagged. Result: Requires Human Review (never blocks approval) | `test_qa004_*`, `test_paraphrase_is_flagged_but_does_not_block_approval`, `test_demo_reports_state_recorded_limitations`, PB-04, PB-05 |
| QA-005 Status inconsistency | Fail | Covered | Status claims checked against recorded request/task/equipment-request statuses -> Contradicted / Partially Supported | `test_verifier_known_ids_come_from_dataset` |
| QA-006 Incomplete report | Fail | **Out of scope** (owner decision) | No mandatory-sections check | - |
| QA-007 Separation of facts, causes and steps | Pass | **Out of scope** (owner decision) | No evidence-boundary check | - |
| QA-008 False repair claim | Fail | Covered | Repair/replace/calibrate claims without log support -> Unsupported | same |

## QA-004 discrepancy: record and resolution
Earlier documents disagreed: the dataset inspection report called QA-004 "partly" covered, the integration summary listed QA-001-005 and QA-008 as covered, and the README of that stage said QA-004 was not covered. Testing confirmed the gap was real: the application's own demonstration report for LF-2026-004 omitted the recorded limitation ("instrument IDs and calibration status were not supplied"; task blocker "Traceability details missing"), which is exactly the failure QA-004 describes.
Resolution: a report-level coverage check (`core/verify.py: coverage_findings`) now flags such omissions, the demonstration generator states recorded limitations verbatim, and the live-AI prompt asks the model to quote them exactly.
Remaining limit: matching is on the recorded wording. A reworded limitation is flagged for a human to confirm (fail-safe), and statements that merely omit nothing recorded cannot be assessed. The check relies on a marker list (`not supplied`, `missing`, `awaiting`, `pending`, `not confirmed`, ...); gaps phrased differently would not be recognised.
