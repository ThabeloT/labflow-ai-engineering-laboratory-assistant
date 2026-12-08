# Testing report

Run 2026-12-08T20:47:19: **112/112 PASS**. Failed-run evidence is preserved in test_evidence_history.jsonl.

|Test|Expected|Actual|Result|
|-|-|-|-|
|test_sha|SHA-256 helper equals hashlib result|as expected|PASS|
|test_validation_rules|Validation finds UNKNOWN_EQUIPMENT and MISSING_DUE_DATE in sample data|as expected|PASS|
|test_overdue|Exactly one task overdue as of 2026-12-06|as expected|PASS|
|test_c1_wrong_equipment|QA1: incorrect equipment ID classed Unsupported|as expected|PASS|
|test_c2_diagnosis|QA2: unsupported confirmed diagnosis classed Unsupported|as expected|PASS|
|test_c3_task_completed|QA3: open task described as Completed classed Contradicted|as expected|PASS|
|test_c4_status_substitution|QA4: equipment status given as request status needs human review|as expected|PASS|
|test_c5_request_completed|QA5: open request described as Completed classed Contradicted|as expected|PASS|
|test_c6_diagnostic_received|QA6: missing diagnostics presented as received classed Unsupported|as expected|PASS|
|test_c7_repair|QA7: unsupported repair claim classed Unsupported|as expected|PASS|
|test_c8_conflict|QA8: conflicting task statuses detected as duplicate-ID finding|as expected|PASS|
|test_supported|Correct statement classed Supported|as expected|PASS|
|test_workflow|Approval needs reviewer ID, is blocked by flawed claims, export only after approval, audit|as expected|PASS|
|test_workbook_parses_to_four_tables_with_mapped_fields|Four operational sheets map to internal field names; row counts 5/6/6/6; no unmapped colum|as expected|PASS|
|test_real_ids_are_accepted_and_clean|Fitted ID patterns accept every real identifier; no blocking errors and no warnings on the|as expected|PASS|
|test_malformed_ids_still_blocked[equipment-UTM-1]|IDs that fit neither the fitted nor the legacy pattern are blocked|as expected|PASS|
|test_malformed_ids_still_blocked[equipment-utm-001]|IDs that fit neither the fitted nor the legacy pattern are blocked|as expected|PASS|
|test_malformed_ids_still_blocked[requests-LF-26-001]|IDs that fit neither the fitted nor the legacy pattern are blocked|as expected|PASS|
|test_malformed_ids_still_blocked[tasks-TASK-1]|IDs that fit neither the fitted nor the legacy pattern are blocked|as expected|PASS|
|test_malformed_ids_still_blocked[logs-LOG-1]|IDs that fit neither the fitted nor the legacy pattern are blocked|as expected|PASS|
|test_malformed_ids_still_blocked[requests-XX-1]|IDs that fit neither the fitted nor the legacy pattern are blocked|as expected|PASS|
|test_malformed_ids_still_blocked[equipment-E-1]|IDs that fit neither the fitted nor the legacy pattern are blocked|as expected|PASS|
|test_workbook_layout_problems_are_reported|Missing sheet or header is a clear error naming it|as expected|PASS|
|test_status_capitalisation_normalised_but_source_preserved|'In progress' is read as 'In Progress' everywhere; the stored rows keep the value as suppl|as expected|PASS|
|test_validation_on_original_is_clean_and_on_defects_finds_exactly_three|Original workbook: 0 findings. Defect copy: UNKNOWN_EQUIPMENT LF-2026-004, STATUS_CONFLICT|as expected|PASS|
|test_fixed_reporting_date_for_overdue|Overdue uses the fixed 2026-12-06 date by default: 0 on the real data; explicit dates give|as expected|PASS|
|test_verifier_known_ids_come_from_dataset|QA scenarios with the real identifiers are classified correctly|as expected|PASS|
|test_demo_reports_for_every_request_verify_cleanly|All five report types, every request and all-records scope: demonstration label, no contra|as expected|PASS|
|test_troubleshooting_report_for_real_request|LF-2026-001 troubleshooting draft states the unknowns and cites real IDs|as expected|PASS|
|test_workbook_import_is_one_version_with_original_preserved|One IMPORT event, one new version, original bytes preserved with matching hash; defective |as expected|PASS|
|test_workbook_with_duplicate_identifier_is_blocked|A duplicate Request ID blocks the workbook; nothing is stored or activated|as expected|PASS|
|test_full_workflow_on_real_workbook_with_restart|Import -> validate -> generate -> verify -> approve -> export (PDF/DOCX/XLSX) -> restart: |as expected|PASS|
|test_flawed_report_on_real_data_cannot_be_approved|A draft with a wrong equipment ID, a false completion and a confirmed diagnosis is flagged|as expected|PASS|
|test_ui_workbook_import_and_dashboard|UI: workbook import via the page; dashboard shows 5/6/3/2/1, 5 outstanding, 0 overdue and |as expected|PASS|
|test_ui_workbook_layout_error_is_blocked|UI: a workbook with the wrong layout shows an error, creates no version and offers no Impo|as expected|PASS|
|test_recorded_limitations_are_extracted_from_the_source|Information gaps in initial observations and task blockers are found; completed/no-gap ite|as expected|PASS|
|test_qa004_report_omitting_limitation_and_request_is_flagged|QA-004: a HYD-004 report that omits the missing reference gauge ID / calibration status, o|as expected|PASS|
|test_qa004_report_stating_limitations_passes|QA-004: the same report with the recorded limitations stated and the request cited produce|as expected|PASS|
|test_paraphrase_is_flagged_but_does_not_block_approval|A reworded limitation falls to human review (fail-safe) and approval is still possible, be|as expected|PASS|
|test_demo_reports_state_recorded_limitations[Maintenance activity summary]|The application's own demo reports include recorded limitations: no coverage findings and |as expected|PASS|
|test_demo_reports_state_recorded_limitations[Troubleshooting report]|The application's own demo reports include recorded limitations: no coverage findings and |as expected|PASS|
|test_demo_reports_state_recorded_limitations[Outstanding maintenance report]|The application's own demo reports include recorded limitations: no coverage findings and |as expected|PASS|
|test_demo_reports_state_recorded_limitations[Management summary]|The application's own demo reports include recorded limitations: no coverage findings and |as expected|PASS|
|test_demo_reports_state_recorded_limitations[Technical email draft]|The application's own demo reports include recorded limitations: no coverage findings and |as expected|PASS|
|test_live_ai_is_never_available_in_public_demo|Even with an API key present, public-demo mode keeps live AI off and generation is refused|as expected|PASS|
|test_public_demo_ui_discloses_limits_and_disables_uploads|Public mode: disclosure banner, no upload widgets, live-AI checkbox disabled even with a k|as expected|PASS|
|test_sample_loaders_work_in_normal_mode_and_preserve_original|Both bundled files load with one click; original bytes preserved; uploaders still present |as expected|PASS|
|test_licence_and_repository_hygiene|MIT licence present; .env.example holds placeholders only; secrets/db/uploads ignored|as expected|PASS|
|test_csv_import|CSV parses to string frame|as expected|PASS|
|test_excel_import_and_sheets|Excel parses and lists sheets|as expected|PASS|
|test_bad_type|Unsupported extension rejected|as expected|PASS|
|test_oversize|Files over 5 MB rejected|as expected|PASS|
|test_malformed_excel|Corrupt xlsx handled safely|as expected|PASS|
|test_import_metadata_versioning|Import records hash, run id and incrementing dataset version|as expected|PASS|
|test_pydantic_bad_id|Invalid identifier format reported with row number|as expected|PASS|
|test_reconcile_detects_and_blocks|Discrepancies detected; unresolved ones block merge|as expected|PASS|
|test_reconcile_missing_row|Row present in one source only is flagged|as expected|PASS|
|test_demo_reports_verify[Maintenance activity summary]|Every demo report type is labelled demonstration and has no contradicted claims|as expected|PASS|
|test_demo_reports_verify[Troubleshooting report]|Every demo report type is labelled demonstration and has no contradicted claims|as expected|PASS|
|test_demo_reports_verify[Outstanding maintenance report]|Every demo report type is labelled demonstration and has no contradicted claims|as expected|PASS|
|test_demo_reports_verify[Management summary]|Every demo report type is labelled demonstration and has no contradicted claims|as expected|PASS|
|test_demo_reports_verify[Technical email draft]|Every demo report type is labelled demonstration and has no contradicted claims|as expected|PASS|
|test_live_unavailable|Live generation refused without API key|as expected|PASS|
|test_live_output_hallucination_flagged|Fake LLM claiming completion/repair is flagged by deterministic verifier|as expected|PASS|
|test_troubleshooting_states_unknowns|Troubleshooting demo states root cause not established|as expected|PASS|
|test_export_draft_labelled|Draft export carries DRAFT label|as expected|PASS|
|test_export_formats[pdf-%PDF]|Approved report exports to each format|as expected|PASS|
|test_export_formats[docx-PK]|Approved report exports to each format|as expected|PASS|
|test_export_formats[xlsx-PK]|Approved report exports to each format|as expected|PASS|
|test_export_contents_approved|Approved export includes reference, review outcome, verification|as expected|PASS|
|test_cannot_approve_flawed|Approval blocked for contradicted report|as expected|PASS|
|test_reject_and_return|Reject and return statuses recorded|as expected|PASS|
|test_audit_events_full_workflow|Audit trail covers generation, submit, review and export|as expected|PASS|
|test_audit_no_secrets|API key never appears in audit log|as expected|PASS|
|test_config_env_example|Example env contains only placeholder|as expected|PASS|
|test_gitignore_excludes_secrets|Secrets and DB excluded from Git|as expected|PASS|
|test_e2e_workflow|Import->Validate->Generate->Verify->Review->Approve->Export|as expected|PASS|
|test_streamlit_all_pages_render|Every page renders in the real Streamlit runtime with no exception|as expected|PASS|
|test_invalid_import_is_blocked_everywhere[no-key-col]|Structural/identifier errors are blocking and the invalid file never becomes the active da|as expected|PASS|
|test_invalid_import_is_blocked_everywhere[bad-id]|Structural/identifier errors are blocking and the invalid file never becomes the active da|as expected|PASS|
|test_invalid_import_is_blocked_everywhere[duplicate-id]|Structural/identifier errors are blocking and the invalid file never becomes the active da|as expected|PASS|
|test_invalid_import_is_blocked_everywhere[empty]|Structural/identifier errors are blocking and the invalid file never becomes the active da|as expected|PASS|
|test_invalid_import_is_blocked_everywhere[bad-task-id]|Structural/identifier errors are blocking and the invalid file never becomes the active da|as expected|PASS|
|test_invalid_import_is_blocked_everywhere[bad-equipment-id]|Structural/identifier errors are blocking and the invalid file never becomes the active da|as expected|PASS|
|test_invalid_import_is_blocked_everywhere[no-log-id]|Structural/identifier errors are blocking and the invalid file never becomes the active da|as expected|PASS|
|test_warnings_do_not_block_valid_import|Blank values and unknown statuses are warnings, not blocking; import succeeds and records |as expected|PASS|
|test_valid_import_still_works|A clean file imports with no errors or warnings|as expected|PASS|
|test_invalid_reconciliation_result_cannot_be_applied|Reconciliation output is gated like an import: nothing stored or activated|as expected|PASS|
|test_ui_blocks_invalid_and_allows_valid|UI: errors disable Import and show a blocking message; nothing is created; a valid file th|as expected|PASS|
|test_ui_warning_only_file_is_allowed_with_warning|UI: warnings are shown separately and do not disable Import|as expected|PASS|
|test_generation_time_version_retained_when_dataset_changes_before_save|Dataset changes between generation and saving: report stays tied to the generation-time ve|as expected|PASS|
|test_unknown_generation_version_refused|Saving against a non-existent dataset version is refused|as expected|PASS|
|test_ui_save_after_dataset_change_keeps_generation_version|UI: generate at DSV-1, another session imports DSV-2, saving still records DSV-1 and warns|as expected|PASS|
|test_migrations_recorded_and_idempotent|Migrations 1 and 2 recorded once; re-running changes nothing|as expected|PASS|
|test_legacy_db_upgrades_without_data_loss|A pre-migration database keeps its report rows and gains the new tables|as expected|PASS|
|test_persistence_after_restart|Imported data, reports and review decisions survive closing and reopening the database|as expected|PASS|
|test_dataset_version_retrieval|Earlier dataset versions remain retrievable and chained to their parent|as expected|PASS|
|test_original_upload_preserved_and_not_overwritable|Stored upload equals original bytes, is read-only, cannot be overwritten, and tampering is|as expected|PASS|
|test_import_metadata_complete|Filename, type, size, SHA-256, timestamp, run ID and dataset version recorded|as expected|PASS|
|test_snapshot_consistency_and_export_uses_snapshot|Approved report keeps its dataset version and verification evidence after newer data is im|as expected|PASS|
|test_blocked_approval_leaves_no_review_snapshot|A blocked approval records no review snapshot and keeps Pending Review|as expected|PASS|
|test_reconciliation_result_loaded_into_dataset|Applied reconciliation becomes the active dataset; source files preserved|as expected|PASS|
|test_explicit_decisions_required[ch0]|Missing, placeholder or invalid decisions are refused|as expected|PASS|
|test_explicit_decisions_required[ch1]|Missing, placeholder or invalid decisions are refused|as expected|PASS|
|test_explicit_decisions_required[ch2]|Missing, placeholder or invalid decisions are refused|as expected|PASS|
|test_explicit_decisions_required[ch3]|Missing, placeholder or invalid decisions are refused|as expected|PASS|
|test_multi_worksheet_reconciliation|All worksheets listed; each table reconciled against its explicitly chosen sheet; unmapped|as expected|PASS|
|test_rejection_recorded_without_storing_file|Rejected file is logged once with metadata and not stored|as expected|PASS|
|test_gitignore_excludes_uploads_and_db|uploads/ and *.db are git-ignored|as expected|PASS|
|test_ui_visits_and_filters_create_no_audit_events|Visiting all pages and changing filters adds no audit events; the explicit button adds exa|as expected|PASS|
|test_ui_upload_import_preserves_file_and_audits_once|UI import stores original file, creates a version, writes exactly one IMPORT event|as expected|PASS|
|test_ui_reconciliation_needs_explicit_choice_then_loads|Apply stays disabled until every discrepancy has a decision, then the result is loaded|as expected|PASS|
