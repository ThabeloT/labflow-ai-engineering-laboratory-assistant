import io, pathlib, sqlite3, pytest, pandas as pd
from streamlit.testing.v1 import AppTest
from core import dataset_map, models, store, workflow as w, ai, export as ex
from core.validation import validate, overdue
from core.verify import verify
ROOT=pathlib.Path(__file__).parent.parent; REAL=ROOT/"sample_data/LabFlow_AI_Fictional_Operations_Dataset.xlsx"; FLAW=ROOT/"sample_data/LabFlow_AI_DEFECTS_demo.xlsx"; APP=str(ROOT/"app.py")
RB=REAL.read_bytes(); FB=FLAW.read_bytes()
@pytest.fixture
def env(tmp_path,monkeypatch):
    monkeypatch.setenv("LABFLOW_DB",str(tmp_path/"p.db")); monkeypatch.setenv("LABFLOW_UPLOADS",str(tmp_path/"up")); monkeypatch.delenv("OPENAI_API_KEY",raising=False); return tmp_path
T,N=dataset_map.parse_workbook(RB)
def tabs(b=RB): return dataset_map.parse_workbook(b)[0]
def test_workbook_parses_to_four_tables_with_mapped_fields():
    "Four operational sheets map to internal field names; row counts 5/6/6/6; no unmapped columns"
    assert {k:len(v) for k,v in T.items()}=={"equipment":5,"requests":6,"logs":6,"tasks":6} and N==[]
    assert {"equipment_id","status","next_service_review"}<=set(T["equipment"].columns) and {"request_id","equipment_id","description","status"}<=set(T["requests"].columns) and {"task_id","request_id","due_date","status"}<=set(T["tasks"].columns)
def test_real_ids_are_accepted_and_clean():
    "Fitted ID patterns accept every real identifier; no blocking errors and no warnings on the original data"
    for k,d in T.items(): assert models.blocking_errors(d,k)==[] and models.warnings(d,k)==[],k
@pytest.mark.parametrize("kind,bad",[("equipment","UTM-1"),("equipment","utm-001"),("requests","LF-26-001"),("tasks","TASK-1"),("logs","LOG-1"),("requests","XX-1"),("equipment","E-1")])
def test_malformed_ids_still_blocked(kind,bad):
    "IDs that fit neither the fitted nor the legacy pattern are blocked"
    d=T[kind].copy(); d.iloc[0,d.columns.get_loc(models.KEY[kind])]=bad; assert models.blocking_errors(d,kind)
def test_workbook_layout_problems_are_reported():
    "Missing sheet or header is a clear error naming it"
    import openpyxl; wb=openpyxl.load_workbook(REAL); del wb["Task Tracker"]; wb["Maintenance Requests"]["A1"]="Req ID"; o=io.BytesIO(); wb.save(o)
    with pytest.raises(ValueError) as e: dataset_map.parse_workbook(o.getvalue())
    assert "Task Tracker" in str(e.value) and "Request ID" in str(e.value)
    with pytest.raises(ValueError): dataset_map.parse_workbook(b"not excel")
def test_status_capitalisation_normalised_but_source_preserved(env):
    "'In progress' is read as 'In Progress' everywhere; the stored rows keep the value as supplied"
    c=w.conn(); store.import_workbook(c,"r.xlsx",RB,tabs()); v,X=store.load_active(c)
    assert set(X["requests"].status)=={"Open","In Progress","Completed"} and set(X["tasks"].status)=={"Open","In Progress","Completed"}
    assert "In progress" in c.execute("select rows_json from dataset_tables where version_id=? and table_name='requests'",(v,)).fetchone()[0]
    assert validate(X["equipment"],X["requests"],X["tasks"])==[]
def test_validation_on_original_is_clean_and_on_defects_finds_exactly_three(env):
    "Original workbook: 0 findings. Defect copy: UNKNOWN_EQUIPMENT LF-2026-004, STATUS_CONFLICT TASK-001, MISSING_DUE_DATE TASK-002 and nothing else"
    c=w.conn(); store.import_workbook(c,"r.xlsx",RB,tabs()); _,X=store.load_active(c); assert validate(X["equipment"],X["requests"],X["tasks"])==[]
    t2=tabs(FB); F=validate(t2["equipment"],t2["requests"],t2["tasks"]); assert sorted((f["rule"],f["source_ref"],f["severity"]) for f in F)==[("MISSING_DUE_DATE","TASK-002","Medium"),("STATUS_CONFLICT","TASK-001","High"),("UNKNOWN_EQUIPMENT","LF-2026-004","High")]
    assert all(f["review_status"]=="Open" and f["action"] for f in F)
def test_fixed_reporting_date_for_overdue(monkeypatch):
    "Overdue uses the fixed 2026-12-06 date by default: 0 on the real data; explicit dates give 1 (12-08) and 5 (12-12)"
    tk=T["tasks"].assign(status=T["tasks"].status.replace({"In progress":"In Progress"})); assert overdue(tk)==0 and overdue(tk,"2026-12-08")==1 and overdue(tk,"2026-12-12")==5
def test_verifier_known_ids_come_from_dataset(env):
    "QA scenarios with the real identifiers are classified correctly"
    c=w.conn(); store.import_workbook(c,"r.xlsx",RB,tabs()); _,X=store.load_active(c); V=lambda s:verify(s,X["equipment"],X["requests"],X["tasks"])[0]
    assert V("LF-2026-001 on UTM-001: request status Open.")=="Supported"                       # QA-001
    assert V("USB port failure confirmed on UTM-001.")=="Unsupported"                           # QA-002 wording
    assert V("Report header says UTM-010 for request LF-2026-001.")=="Unsupported"              # QA-003 wrong equipment ID
    assert V("CNC-002 preventive inspection is open.")=="Contradicted"                          # QA-005 status inconsistency
    assert V("CNC-002 preventive inspection is completed.")=="Supported"
    assert V("UTM-001 has an open request.")=="Partially Supported"                             # UTM-001 has Open and In Progress requests
    assert V("UTM-001 has been repaired.")=="Unsupported"                                       # QA-008
    assert V("Request LF-2026-001 has been completed.")=="Contradicted" and V("TASK-001 was completed.")=="Contradicted" and V("TASK-006 was completed.")=="Supported"
    assert V("LF-2026-099 was inspected.")=="Unsupported" and V("TASK-099 was completed.")=="Unsupported"
    assert V("Equipment UTM-001 status is Operational for request LF-2026-001.")=="Requires Human Review"
def test_demo_reports_for_every_request_verify_cleanly(env):
    "All five report types, every request and all-records scope: demonstration label, no contradicted/unsupported lines"
    c=w.conn(); store.import_workbook(c,"r.xlsx",RB,tabs()); _,X=store.load_active(c); eq,rq,tk=X["equipment"],X["requests"],X["tasks"]
    for k in ai.KINDS:
        for rid in [None]+list(rq.request_id):
            t,m,res=ai.generate(k,eq,rq,tk,rid); assert m=="Demonstration" and not any(r[1] in("Contradicted","Unsupported") for r in res),(k,rid,[r for r in res if r[1] in("Contradicted","Unsupported")])
def test_troubleshooting_report_for_real_request(env):
    "LF-2026-001 troubleshooting draft states the unknowns and cites real IDs"
    c=w.conn(); store.import_workbook(c,"r.xlsx",RB,tabs()); _,X=store.load_active(c); t,_,_=ai.generate("Troubleshooting report",X["equipment"],X["requests"],X["tasks"],"LF-2026-001")
    assert "LF-2026-001 on UTM-001" in t and "Root cause has not yet been established." in t and "TASK-001" in t and "TASK-002" in t
def test_workbook_import_is_one_version_with_original_preserved(env):
    "One IMPORT event, one new version, original bytes preserved with matching hash; defective workbook still imports (warnings only)"
    from core.data import sha256
    c=w.conn(); run,v=store.import_workbook(c,"orig.xlsx",RB,tabs()); assert v=="DSV-2" and c.execute("select count(*) from audit where event_type='IMPORT'").fetchone()[0]==1
    assert store.read_upload(c,run)==RB and c.execute("select sha256 from imports where run_id=?",(run,)).fetchone()[0]==sha256(RB)=="17e0c059c8e2ee497971a0f27d6ae11e4f2308cd4c8e557c4c2bb8977ce0196d"
    store.import_workbook(c,"flaw.xlsx",FB,tabs(FB)); assert store.active_id(c)=="DSV-3"
def test_workbook_with_duplicate_identifier_is_blocked(env):
    "A duplicate Request ID blocks the workbook; nothing is stored or activated"
    t=tabs(); t["requests"].iloc[1,t["requests"].columns.get_loc("request_id")]="LF-2026-001"; c=w.conn(); store.load_active(c)
    with pytest.raises(ValueError,match="Import blocked"): store.import_workbook(c,"x.xlsx",RB,t)
    assert store.active_id(c)=="DSV-1" and c.execute("select count(*) from uploaded_files").fetchone()[0]==0
def test_full_workflow_on_real_workbook_with_restart(env):
    "Import -> validate -> generate -> verify -> approve -> export (PDF/DOCX/XLSX) -> restart: everything persists and exports use the stored snapshot"
    from docx import Document
    c=w.conn(); _,v=store.import_workbook(c,"orig.xlsx",RB,tabs()); _,X=store.load_active(c); assert validate(X["equipment"],X["requests"],X["tasks"])==[]
    text,mode,res=ai.generate("Troubleshooting report",X["equipment"],X["requests"],X["tasks"],"LF-2026-001"); i=store.save_report(c,"Troubleshooting LF-2026-001",text,mode,v,res)
    assert store.decide(c,i,"Approved","A. Tester","ok")==v; c.close()
    c2=w.conn(); assert store.active_id(c2)==v and c2.execute("select status,reviewer from reports where id=?",(i,)).fetchone()[:]==("Approved","A. Tester")
    assert ex.export_report(c2,i,"pdf")[:4]==b"%PDF" and ex.export_report(c2,i,"xlsx")[:2]==b"PK"
    t="\n".join(p.text for p in Document(io.BytesIO(ex.export_report(c2,i,"docx"))).paragraphs); assert "APPROVED REPORT" in t and "LF-2026-001" in t and f"Dataset version: {v}" in t and "A. Tester" in t
def test_flawed_report_on_real_data_cannot_be_approved(env):
    "A draft with a wrong equipment ID, a false completion and a confirmed diagnosis is flagged and approval is blocked"
    c=w.conn(); _,v=store.import_workbook(c,"orig.xlsx",RB,tabs()); i=store.save_report(c,"bad","UTM-010 was inspected.\nLF-2026-001 has been completed.\nUSB port failure confirmed on UTM-001.","Demonstration",v)
    with pytest.raises(PermissionError): store.decide(c,i,"Approved","A. Tester")
def test_ui_workbook_import_and_dashboard(env):
    "UI: workbook import via the page; dashboard shows 5/6/3/2/1, 5 outstanding, 0 overdue and the fixed reporting date"
    at=AppTest.from_file(APP,default_timeout=60).run(); at.sidebar.radio[0].set_value("Data Import").run(); at.file_uploader(key="wb").upload("w.xlsx",RB,"application/octet-stream").run()
    b=[x for x in at.button if x.label.startswith("Import workbook")][0]; assert not b.proto.disabled and not at.error; b.click().run(); assert not at.exception
    at.sidebar.radio[0].set_value("Executive Dashboard").run(); m={x.label:x.value for x in at.metric}
    assert (m["Equipment"],m["Requests"],m["Open"],m["In progress"],m["Completed"],m["Outstanding tasks"],m["Overdue"])==("5","6","3","2","1","5","0") and any("2026-12-06" in x.value for x in at.caption)
def test_ui_workbook_layout_error_is_blocked(env):
    "UI: a workbook with the wrong layout shows an error, creates no version and offers no Import button"
    import openpyxl; wb=openpyxl.load_workbook(REAL); del wb["Task Tracker"]; o=io.BytesIO(); wb.save(o)
    at=AppTest.from_file(APP,default_timeout=60).run(); at.sidebar.radio[0].set_value("Data Import").run(); at.file_uploader(key="wb").upload("w.xlsx",o.getvalue(),"application/octet-stream").run()
    assert any("Task Tracker" in e.value for e in at.error) and not [x for x in at.button if x.label.startswith("Import workbook")]
    assert sqlite3.connect(env/"p.db").execute("select count(*) from dataset_versions").fetchone()[0]==1
