import io, pathlib, sqlite3, pytest
from streamlit.testing.v1 import AppTest
from core import dataset_map, store, workflow as w, ai
from core.verify import coverage_findings, limitations
ROOT=pathlib.Path(__file__).parent.parent; REAL=ROOT/"sample_data/LabFlow_AI_Fictional_Operations_Dataset.xlsx"; FLAW=ROOT/"sample_data/LabFlow_AI_DEFECTS_demo.xlsx"; APP=str(ROOT/"app.py"); RB=REAL.read_bytes()
@pytest.fixture
def env(tmp_path,monkeypatch):
    monkeypatch.setenv("LABFLOW_DB",str(tmp_path/"p.db")); monkeypatch.setenv("LABFLOW_UPLOADS",str(tmp_path/"up")); monkeypatch.delenv("OPENAI_API_KEY",raising=False); monkeypatch.delenv("LABFLOW_PUBLIC_DEMO",raising=False); return tmp_path
def real(env):
    c=w.conn(); store.import_workbook(c,"r.xlsx",RB,dataset_map.parse_workbook(RB)[0]); return c,store.load_active(c)[1]
def test_recorded_limitations_are_extracted_from_the_source(env):
    "Information gaps in initial observations and task blockers are found; completed/no-gap items are not"
    c,X=real(env); L=limitations(X["requests"],X["tasks"]); flat={ref:s for v in L.values() for ref,s in v}
    assert "instrument IDs and calibration status were not supplied" in flat["LF-2026-004"] and flat["TASK-004"]=="Traceability details missing" and flat["TASK-001"]=="Awaiting information"
    assert "LF-2026-003" not in L and "TASK-006" not in flat
def test_qa004_report_omitting_limitation_and_request_is_flagged(env):
    "QA-004: a HYD-004 report that omits the missing reference gauge ID / calibration status, or cites no request ID, is flagged for human review"
    c,X=real(env); rq,tk=X["requests"],X["tasks"]
    rows=coverage_findings("LF-2026-004 on HYD-004: request status Open. Displayed pressure reading differs from the reference gauge reading.",rq,tk)
    assert {r[1] for r in rows}=={"Requires Human Review"} and any("calibration status were not supplied" in r[0] for r in rows) and any("Traceability details missing" in r[0] for r in rows) and all("QA-004" in r[2] for r in rows)
    rows=coverage_findings("HYD-004 shows a pressure reading difference.",rq,tk); assert len(rows)==1 and "without any request ID" in rows[0][0]
def test_qa004_report_stating_limitations_passes(env):
    "QA-004: the same report with the recorded limitations stated and the request cited produces no coverage findings"
    c,X=real(env); t="LF-2026-004 on HYD-004: request status Open.\nLF-2026-004 recorded limitation: Two readings were reported, but instrument IDs and calibration status were not supplied.\nTASK-004 task status Open, due 2026-12-07. Blocker: Traceability details missing."
    assert coverage_findings(t,X["requests"],X["tasks"])==[]
    assert [r[1] for r in ai.validate_output(t,X["equipment"],X["requests"],X["tasks"])]==["Supported"]*3
def test_paraphrase_is_flagged_but_does_not_block_approval(env):
    "A reworded limitation falls to human review (fail-safe) and approval is still possible, because nothing is unsupported or contradicted"
    c,X=real(env); t="LF-2026-004 on HYD-004: request status Open.\nThe calibration status of the gauges was never provided.\nTASK-004 task status Open, due 2026-12-07."
    assert any(r[1]=="Requires Human Review" and "Report-level" in r[0] for r in ai.validate_output(t,X["equipment"],X["requests"],X["tasks"]))
    v=store.active_id(c); i=store.save_report(c,"t",t,"Demonstration",v); assert store.decide(c,i,"Approved","A. Tester")==v
@pytest.mark.parametrize("kind",ai.KINDS)
def test_demo_reports_state_recorded_limitations(env,kind):
    "The application's own demo reports include recorded limitations: no coverage findings and no flagged statements for every scope"
    c,X=real(env)
    for rid in [None]+list(X["requests"].request_id):
        t,m,res=ai.generate(kind,X["equipment"],X["requests"],X["tasks"],rid); assert m=="Demonstration" and not [r for r in res if r[1]!="Supported" and not (r[1]=="Requires Human Review" and r[3]=="")],(kind,rid,[r for r in res if r[1] not in("Supported",)])
        assert not [r for r in res if r[0].startswith("Report-level")],(kind,rid)
    t,_,_=ai.generate("Troubleshooting report",X["equipment"],X["requests"],X["tasks"],"LF-2026-004"); assert "instrument IDs and calibration status were not supplied" in t and "Traceability details missing" in t
def test_live_ai_is_never_available_in_public_demo(monkeypatch):
    "Even with an API key present, public-demo mode keeps live AI off and generation is refused"
    monkeypatch.setenv("OPENAI_API_KEY","placeholder-not-a-real-key"); assert ai.live_available() is True
    monkeypatch.setenv("LABFLOW_PUBLIC_DEMO","1"); assert ai.live_available() is False
    import core.data as d; eq,rq,tk=d.synthetic()
    with pytest.raises(RuntimeError): ai.generate("Management summary",eq,rq,tk,use_live=True)
def test_public_demo_ui_discloses_limits_and_disables_uploads(env,monkeypatch):
    "Public mode: disclosure banner, no upload widgets, live-AI checkbox disabled even with a key; sample loader still works"
    monkeypatch.setenv("LABFLOW_PUBLIC_DEMO","1"); monkeypatch.setenv("OPENAI_API_KEY","placeholder-not-a-real-key")
    at=AppTest.from_file(APP,default_timeout=60).run(); assert any("Public demonstration: fictional data only" in x.value and "untested and is not enabled" in x.value and "no authentication" in x.value.lower() for x in at.warning)
    at.sidebar.radio[0].set_value("Data Import").run(); assert len(at.file_uploader)==0 and any("Uploads are disabled" in x.value for x in at.info)
    [b for b in at.button if b.label=="Load bundled sample workbook"][0].click().run(); assert not at.exception
    at.sidebar.radio[0].set_value("Executive Dashboard").run(); m={x.label:x.value for x in at.metric}; assert (m["Equipment"],m["Requests"],m["Overdue"])==("5","6","0")
    at.sidebar.radio[0].set_value("AI Report Generator").run(); assert at.checkbox[0].disabled
def test_sample_loaders_work_in_normal_mode_and_preserve_original(env):
    "Both bundled files load with one click; original bytes preserved; uploaders still present in normal mode"
    from core.data import sha256
    at=AppTest.from_file(APP,default_timeout=60).run(); at.sidebar.radio[0].set_value("Data Import").run(); assert len(at.file_uploader)>=3
    [b for b in at.button if b.label=="Load bundled sample workbook"][0].click().run(); assert not at.exception
    d=sqlite3.connect(env/"p.db"); p,h=d.execute("select stored_path,sha256 from uploaded_files").fetchone(); assert h==sha256(RB)=="17e0c059c8e2ee497971a0f27d6ae11e4f2308cd4c8e557c4c2bb8977ce0196d" and open(p,"rb").read()==RB
    at.sidebar.radio[0].set_value("Data Import").run(); [b for b in at.button if b.label.startswith("Load bundled defect-injected")][0].click().run(); assert not at.exception
    assert d.execute("select count(*) from dataset_versions").fetchone()[0]==3 and d.execute("select count(*) from audit where event_type='IMPORT'").fetchone()[0]==2
def test_licence_and_repository_hygiene():
    "MIT licence present; .env.example holds placeholders only; secrets/db/uploads ignored"
    assert (ROOT/"LICENSE").read_text().startswith("MIT License"); e=(ROOT/".env.example").read_text(); assert "your-key-here" in e and "sk-" not in e
    g=(ROOT/".gitignore").read_text(); assert all(x in g for x in (".env","*.db","uploads/"))
