import io, os, pathlib, sqlite3, stat, pytest, pandas as pd
from streamlit.testing.v1 import AppTest
from core import store, workflow as w, importer as imp, export as ex, ai
from core.data import sha256, synthetic
APP=str(pathlib.Path(__file__).parent.parent/"app.py"); PH="— select —"
@pytest.fixture
def env(tmp_path,monkeypatch):
    monkeypatch.setenv("LABFLOW_DB",str(tmp_path/"p.db")); monkeypatch.setenv("LABFLOW_UPLOADS",str(tmp_path/"up")); monkeypatch.delenv("OPENAI_API_KEY",raising=False); return tmp_path
def csvb(df): return df.to_csv(index=False).encode()
def xlsb(d):
    b=io.BytesIO()
    with pd.ExcelWriter(b) as x:
        for k,v in d.items(): v.to_excel(x,sheet_name=k,index=False)
    return b.getvalue()
eq,rq,tk=synthetic()
def db(env): return sqlite3.connect(env/"p.db")
def n_audit(env): return db(env).execute("select count(*) from audit").fetchone()[0]
def test_migrations_recorded_and_idempotent(env):
    "Migrations 1 and 2 recorded once; re-running changes nothing"
    c=w.conn(); from core.migrations import migrate; migrate(c); migrate(c)
    assert [r[0] for r in c.execute("select version from schema_migrations order by 1")]==[1,2]
def test_legacy_db_upgrades_without_data_loss(env):
    "A pre-migration database keeps its report rows and gains the new tables"
    d=sqlite3.connect(env/"p.db"); d.execute("create table reports(id,title,body,mode,status,reviewer,comment,decided,created)"); d.execute("insert into reports values('RPT-OLD','t','b','Demonstration','Draft',null,null,null,'2026-01-01')"); d.commit(); d.close()
    c=w.conn(); assert c.execute("select id from reports").fetchone()[0]=="RPT-OLD" and c.execute("select count(*) from dataset_versions").fetchone()[0]==0
def test_persistence_after_restart(env):
    "Imported data, reports and review decisions survive closing and reopening the database"
    c=w.conn(); v0,_=store.load_active(c); r2=pd.concat([rq,rq.iloc[[0]].assign(request_id="MR-004")]); run,v1=store.import_table(c,"r.csv",csvb(r2),"requests",r2)
    i=store.save_report(c,"Maintenance activity summary","MR-001 on EQ-001: request status Open.","Demonstration"); store.decide(c,i,"Approved","rev1","ok"); c.close()
    c2=w.conn(); v,T=store.load_active(c2); assert v==v1 and len(T["requests"])==4 and len(T["logs"])==2
    assert c2.execute("select status,reviewer from reports where id=?",(i,)).fetchone()[:]==("Approved","rev1")
def test_dataset_version_retrieval(env):
    "Earlier dataset versions remain retrievable and chained to their parent"
    c=w.conn(); store.load_active(c); r2=rq.assign(status="Completed"); store.import_table(c,"r.csv",csvb(r2),"requests",r2)
    assert list(store.get_version(c,"DSV-1")["requests"].status)==["Open","In Progress","Completed"] and set(store.get_version(c,"DSV-2")["requests"].status)=={"Completed"}
    assert c.execute("select parent_version from dataset_versions where version_id='DSV-2'").fetchone()[0]=="DSV-1"
def test_original_upload_preserved_and_not_overwritable(env):
    "Stored upload equals original bytes, is read-only, cannot be overwritten, and tampering is detected"
    c=w.conn(); b=csvb(rq); run,v=store.import_table(c,"My File.csv",b,"requests",rq); assert store.read_upload(c,run)==b
    p=c.execute("select stored_path from uploaded_files where run_id=?",(run,)).fetchone()[0]; assert not os.stat(p).st_mode&stat.S_IWUSR
    with pytest.raises(FileExistsError): store.store_upload(c,"My File.csv",b"other",run)
    os.chmod(p,0o644); open(p,"ab").write(b"x")
    with pytest.raises(ValueError): store.read_upload(c,run)
def test_import_metadata_complete(env):
    "Filename, type, size, SHA-256, timestamp, run ID and dataset version recorded"
    c=w.conn(); b=csvb(rq); run,v=store.import_table(c,"r.csv",b,"requests",rq); r=c.execute("select * from imports where run_id=?",(run,)).fetchone()
    assert (r["filename"],r["ftype"],r["size"],r["sha256"],r["dataset_version"])==("r.csv","csv",len(b),sha256(b),v) and r["ts"]
def test_snapshot_consistency_and_export_uses_snapshot(env):
    "Approved report keeps its dataset version and verification evidence after newer data is imported"
    from docx import Document
    c=w.conn(); i=store.save_report(c,"T","MR-001 on EQ-001: request status Open.","Demonstration"); v=store.decide(c,i,"Approved","rev1","ok")
    s=c.execute("select * from report_snapshots where report_id=? and stage='review'",(i,)).fetchone(); assert s["dataset_version"]==v and s["body_sha256"]==sha256(b"MR-001 on EQ-001: request status Open.")
    r2=rq.assign(status="Completed"); store.import_table(c,"r.csv",csvb(r2),"requests",r2)
    t="\n".join(p.text for p in Document(io.BytesIO(ex.export_report(c,i,"docx"))).paragraphs); assert "Dataset version: DSV-1" in t and "[Supported]" in t and "APPROVED REPORT" in t
    c.execute("update reports set body='tampered' where id=?",(i,)); c.commit()
    with pytest.raises(ValueError): ex.export_report(c,i,"pdf")
def test_blocked_approval_leaves_no_review_snapshot(env):
    "A blocked approval records no review snapshot and keeps Pending Review"
    c=w.conn(); i=store.save_report(c,"T","MR-001 was completed.","Demonstration")
    with pytest.raises(PermissionError): store.decide(c,i,"Approved","rev1")
    assert c.execute("select count(*) from report_snapshots where stage='review'").fetchone()[0]==0 and c.execute("select status from reports").fetchone()[0]=="Pending Review"
def test_reconciliation_result_loaded_into_dataset(env):
    "Applied reconciliation becomes the active dataset; source files preserved"
    c=w.conn(); store.load_active(c); b=rq.copy(); b.loc[0,"status"]="Completed"; D=imp.reconcile(rq,b,"request_id")
    m=imp.resolve(rq,b,"request_id",D,{(D[0]["key"],"status"):"b"}); a,bb=csvb(rq),xlsb({"S":b}); v=store.apply_reconciliation(c,[("a.csv",a),("b.xlsx",bb)],{"requests":m})
    v2,T=store.load_active(c); assert v2==v and T["requests"].set_index("request_id").at["MR-001","status"]=="Completed"
    assert c.execute("select count(*) from uploaded_files").fetchone()[0]==2 and c.execute("select count(*) from imports where outcome='RECONCILIATION SOURCE'").fetchone()[0]==2
@pytest.mark.parametrize("ch",[{},{("MR-001","status"):PH},{("MR-001","status"):"x"},{("MR-001","status"):"keep"}])
def test_explicit_decisions_required(ch):
    "Missing, placeholder or invalid decisions are refused"
    b=rq.copy(); b.loc[0,"status"]="Completed"; D=imp.reconcile(rq,b,"request_id")
    with pytest.raises(ValueError): imp.resolve(rq,b,"request_id",D,ch)
def test_multi_worksheet_reconciliation():
    "All worksheets listed; each table reconciled against its explicitly chosen sheet; unmapped tables skipped"
    e2=eq.assign(status="Operational"); r2=rq.assign(status="Open"); t2=tk.assign(status="Open")
    xb=xlsb({"Equipment Register":e2,"Maintenance Requests":r2,"Task Tracker":t2}); assert [i["sheet"] for i in imp.inspect_workbook(xb)]==["Equipment Register","Maintenance Requests","Task Tracker"]
    out=imp.reconcile_workbook({"equipment":eq,"requests":rq,"tasks":tk},xb,{"equipment":"Equipment Register","requests":"Maintenance Requests"},{"equipment":"equipment_id","requests":"request_id","tasks":"task_id"})
    assert set(out)=={"equipment","requests"} and {d["key"] for d in out["equipment"][2]}=={"EQ-002"} and {d["key"] for d in out["requests"][2]}=={"MR-002","MR-003"}
def test_rejection_recorded_without_storing_file(env):
    "Rejected file is logged once with metadata and not stored"
    c=w.conn(); w.audit(c,"X"); store.record_rejection(c,"a.csv",b"x","too big"); assert c.execute("select outcome from imports").fetchone()[0].startswith("REJECTED") and not os.path.exists(env/"up")
def test_gitignore_excludes_uploads_and_db(): 
    "uploads/ and *.db are git-ignored"; s=open(pathlib.Path(__file__).parent.parent/".gitignore").read(); assert "uploads/" in s and "*.db" in s
def test_ui_visits_and_filters_create_no_audit_events(env):
    "Visiting all pages and changing filters adds no audit events; the explicit button adds exactly one"
    at=AppTest.from_file(APP,default_timeout=30).run(); base=n_audit(env); assert base==1 and not at.exception
    for p in at.sidebar.radio[0].options: at.sidebar.radio[0].set_value(p).run()
    at.sidebar.radio[0].set_value("Equipment Register").run(); at.selectbox(key="Equipment Registerstatus").set_value("Operational").run()
    at.sidebar.radio[0].set_value("Data Validation").run(); at.selectbox(key="Data Validationseverity").set_value("High").run(); assert n_audit(env)==base
    [b for b in at.button if b.label.startswith("Record validation")][0].click().run(); assert n_audit(env)==base+1
def test_ui_upload_import_preserves_file_and_audits_once(env):
    "UI import stores original file, creates a version, writes exactly one IMPORT event"
    at=AppTest.from_file(APP,default_timeout=30).run(); at.sidebar.radio[0].set_value("Data Import").run(); b=csvb(rq.assign(status="Completed"))
    at.selectbox[0].set_value("requests").run(); at.file_uploader(key="imp").upload("req.csv",b,"text/csv").run()
    [x for x in at.button if x.label.startswith("Import")][0].click().run(); assert not at.exception
    d=db(env); assert d.execute("select count(*) from audit where event_type='IMPORT'").fetchone()[0]==1 and d.execute("select count(*) from dataset_versions").fetchone()[0]==2
    p=d.execute("select stored_path from uploaded_files").fetchone()[0]; assert open(p,"rb").read()==b
def test_ui_reconciliation_needs_explicit_choice_then_loads(env):
    "Apply stays disabled until every discrepancy has a decision, then the result is loaded"
    b=rq.copy(); b.loc[0,"status"]="Completed"; at=AppTest.from_file(APP,default_timeout=30).run(); at.sidebar.radio[0].set_value("Data Import").run()
    at.file_uploader(key="rx").upload("wb.xlsx",xlsb({"Other":eq,"Maintenance Requests":b}),"application/octet-stream").run(); at.file_uploader(key="rcrequests").upload("r.csv",csvb(rq),"text/csv").run()
    at.selectbox(key="rsrequests").set_value("Maintenance Requests").run(); at.selectbox(key="rkrequests").set_value("request_id").run()
    ap=lambda: [x for x in at.button if x.label.startswith("Apply")][0]; assert ap().proto.disabled and at.selectbox(key="decrequestsMR-001status").value==PH
    at.selectbox(key="decrequestsMR-001status").set_value("b").run(); assert not ap().proto.disabled; ap().click().run(); assert not at.exception
    d=db(env); assert d.execute("select count(*) from audit where event_type='RECONCILE'").fetchone()[0]==1 and d.execute("select count(*) from uploaded_files").fetchone()[0]==2
    at.sidebar.radio[0].set_value("Maintenance Requests").run(); assert "DSV-2" in at.sidebar.caption[0].value
