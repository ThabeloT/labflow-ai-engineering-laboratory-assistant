import io, json, os, pathlib, sqlite3, pytest, pandas as pd
from streamlit.testing.v1 import AppTest
from core import store, workflow as w, models, ai
from core.data import synthetic, synthetic_log
APP=str(pathlib.Path(__file__).parent.parent/"app.py")
eq,rq,tk=synthetic(); lg=synthetic_log()
@pytest.fixture
def env(tmp_path,monkeypatch):
    monkeypatch.setenv("LABFLOW_DB",str(tmp_path/"p.db")); monkeypatch.setenv("LABFLOW_UPLOADS",str(tmp_path/"up")); monkeypatch.delenv("OPENAI_API_KEY",raising=False); return tmp_path
def csvb(df): return df.to_csv(index=False).encode()
def db(env): return sqlite3.connect(env/"p.db")
BAD=[("requests",rq.drop(columns="request_id")),("requests",rq.assign(request_id=["XX-1","MR-002","MR-003"])),("requests",rq.assign(request_id=["MR-001","MR-001","MR-003"])),("requests",rq.iloc[0:0]),
     ("tasks",tk.assign(task_id=["TT-1","T-2","T-3"])),("equipment",eq.assign(equipment_id=["E-1","EQ-002","EQ-003"])),("logs",lg.drop(columns="log_id"))]
@pytest.mark.parametrize("kind,df",BAD,ids=["no-key-col","bad-id","duplicate-id","empty","bad-task-id","bad-equipment-id","no-log-id"])
def test_invalid_import_is_blocked_everywhere(env,kind,df):
    "Structural/identifier errors are blocking and the invalid file never becomes the active dataset, is not stored, and writes no IMPORT event"
    assert models.blocking_errors(df,kind)
    c=w.conn(); v0,T0=store.load_active(c); n_aud=c.execute("select count(*) from audit").fetchone()[0]
    with pytest.raises(ValueError,match="Import blocked"): store.import_table(c,"bad.csv",csvb(df),kind,df)
    assert store.active_id(c)==v0 and c.execute("select count(*) from dataset_versions").fetchone()[0]==1
    assert c.execute("select count(*) from uploaded_files").fetchone()[0]==0 and not os.path.exists(env/"up") and c.execute("select count(*) from audit").fetchone()[0]==n_aud
    assert store.get_version(c,v0)[kind].equals(T0[kind])
def test_warnings_do_not_block_valid_import(env):
    "Blank values and unknown statuses are warnings, not blocking; import succeeds and records the warning count"
    df=rq.assign(description=["","x","y"],status=["Open","Weird","Completed"]); assert models.blocking_errors(df,"requests")==[]
    msgs=" ".join(x["message"] for x in models.warnings(df,"requests")); assert "blank value" in msgs and "not Open/In Progress/Completed" in msgs
    c=w.conn(); run,v=store.import_table(c,"w.csv",csvb(df),"requests",df,"OK with 2 warnings"); assert store.active_id(c)==v=="DSV-2"
    assert c.execute("select outcome from imports where run_id=?",(run,)).fetchone()[0]=="OK with 2 warnings"
def test_valid_import_still_works(env):
    "A clean file imports with no errors or warnings"
    assert models.blocking_errors(rq,"requests")==[] and models.warnings(rq,"requests")==[]
    c=w.conn(); store.import_table(c,"ok.csv",csvb(rq),"requests",rq); assert c.execute("select count(*) from uploaded_files").fetchone()[0]==1
def test_invalid_reconciliation_result_cannot_be_applied(env):
    "Reconciliation output is gated like an import: nothing stored or activated"
    c=w.conn(); store.load_active(c); bad=rq.assign(request_id=["XX-1","MR-002","MR-003"])
    with pytest.raises(ValueError,match="Import blocked"): store.apply_reconciliation(c,[("a.csv",b"x")],{"requests":bad})
    assert store.active_id(c)=="DSV-1" and c.execute("select count(*) from uploaded_files").fetchone()[0]==0
def _bad_upload(at,df):
    at.sidebar.radio[0].set_value("Data Import").run(); at.selectbox[0].set_value("requests").run(); at.file_uploader(key="imp").upload("f.csv",csvb(df),"text/csv").run()
    return [x for x in at.button if x.label.startswith("Import")][0]
def test_ui_blocks_invalid_and_allows_valid(env):
    "UI: errors disable Import and show a blocking message; nothing is created; a valid file then imports"
    at=AppTest.from_file(APP,default_timeout=30).run(); b=_bad_upload(at,rq.assign(request_id=["XX-1","MR-002","MR-003"]))
    assert b.proto.disabled and any("blocking error" in e.value for e in at.error); d=db(env); assert d.execute("select count(*) from dataset_versions").fetchone()[0]==1 and d.execute("select count(*) from uploaded_files").fetchone()[0]==0
    b=_bad_upload(at,rq.assign(status="Completed")); assert not b.proto.disabled; b.click().run(); assert not at.exception
    assert db(env).execute("select count(*) from dataset_versions").fetchone()[0]==2
def test_ui_warning_only_file_is_allowed_with_warning(env):
    "UI: warnings are shown separately and do not disable Import"
    at=AppTest.from_file(APP,default_timeout=30).run(); b=_bad_upload(at,rq.assign(description=["","x","y"]))
    assert not b.proto.disabled and any("non-blocking warning" in x.value for x in at.warning) and not at.error
def test_generation_time_version_retained_when_dataset_changes_before_save(env):
    "Dataset changes between generation and saving: report stays tied to the generation-time version and its verification evidence, through review"
    c=w.conn(); v1,T=store.load_active(c); text="MR-001 request status Completed."
    res=ai.validate_output(text,T["equipment"],T["requests"],T["tasks"]); assert res[0][1]=="Contradicted"
    r2=rq.assign(status="Completed"); store.import_table(c,"r.csv",csvb(r2),"requests",r2); assert store.active_id(c)=="DSV-2"
    N=store.get_version(c,"DSV-2"); assert ai.validate_output(text,N["equipment"],N["requests"],N["tasks"])[0][1]=="Supported"   # newer data would have hidden the problem
    i=store.save_report(c,"T",text,"Demonstration",dataset_version=v1,results=res)
    s=c.execute("select * from report_snapshots where report_id=? and stage='generation'",(i,)).fetchone(); assert s["dataset_version"]==v1=="DSV-1" and json.loads(s["results_json"])==[list(x) for x in res]
    assert store.report_source(c,i)==v1
    with pytest.raises(PermissionError): store.decide(c,i,"Approved","rev1")
    assert store.decide(c,i,"Rejected","rev1")==v1
    assert c.execute("select dataset_version from report_snapshots where report_id=? and stage='review'",(i,)).fetchone()[0]==v1
def test_unknown_generation_version_refused(env):
    "Saving against a non-existent dataset version is refused"
    c=w.conn(); store.load_active(c)
    with pytest.raises(ValueError): store.save_report(c,"T","MR-001 request status Open.","Demonstration",dataset_version="DSV-99")
def test_ui_save_after_dataset_change_keeps_generation_version(env):
    "UI: generate at DSV-1, another session imports DSV-2, saving still records DSV-1 and warns"
    at=AppTest.from_file(APP,default_timeout=30).run(); at.sidebar.radio[0].set_value("AI Report Generator").run(); [x for x in at.button if x.label=="Generate draft"][0].click().run()
    c=w.conn(); r2=rq.assign(status="Completed"); store.import_table(c,"r.csv",csvb(r2),"requests",r2); c.close(); at.run()
    assert any("DSV-2" in x.value and "DSV-1" in x.value for x in at.warning); [x for x in at.button if x.label.startswith("Save as draft")][0].click().run(); assert not at.exception
    assert db(env).execute("select dataset_version from report_snapshots where stage='generation'").fetchone()[0]=="DSV-1"
