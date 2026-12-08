import io, pytest, pandas as pd
from core import importer as imp, ai, export as ex, workflow as w, models
from core.data import synthetic, sha256
from core.validation import validate
eq,rq,tk=synthetic()
@pytest.fixture
def c(tmp_path): return w.conn(str(tmp_path/"t.db"))
def xl(df):
    b=io.BytesIO(); df.to_excel(b,index=False); return b.getvalue()
def test_csv_import():
    "CSV parses to string frame"; assert len(imp.read("a.csv",rq.to_csv(index=False).encode()))==3
def test_excel_import_and_sheets():
    "Excel parses and lists sheets"; b=xl(rq); assert imp.sheets(b)==["Sheet1"] and len(imp.read("a.xlsx",b))==3
def test_bad_type(): 
    "Unsupported extension rejected"
    with pytest.raises(ValueError): imp.read("a.exe",b"x")
def test_oversize():
    "Files over 5 MB rejected"
    with pytest.raises(ValueError): imp.read("a.csv",b"x"*5_000_001)
def test_malformed_excel():
    "Corrupt xlsx handled safely"
    with pytest.raises(ValueError): imp.read("a.xlsx",b"notexcel")
def test_import_metadata_versioning(c):
    "Import records hash, run id and incrementing dataset version"
    b=b"a,b\n1,2\n"; r1=imp.record(c,"x.csv",b,"OK"); r2=imp.record(c,"y.csv",b,"OK")
    assert r1[1]=="DSV-1" and r2[1]=="DSV-2" and c.execute("select sha256 from imports").fetchone()[0]==sha256(b)
def test_pydantic_bad_id():
    "Invalid identifier format reported with row number"
    e=models.check_rows(pd.DataFrame({"request_id":["XX-1"]}),"requests"); assert e and e[0]["row"]==2
def test_reconcile_detects_and_blocks():
    "Discrepancies detected; unresolved ones block merge"
    b=rq.copy(); b.loc[0,"status"]="Completed"; d=imp.reconcile(rq,b,"request_id"); assert d and d[0]["field"]=="status"
    with pytest.raises(ValueError): imp.resolve(rq,b,"request_id",d,{})
    m=imp.resolve(rq,b,"request_id",d,{(d[0]["key"],"status"):"b"}); assert m.set_index("request_id").at["MR-001","status"]=="Completed"
def test_reconcile_missing_row():
    "Row present in one source only is flagged"
    d=imp.reconcile(rq,rq.iloc[:2],"request_id"); assert d[0]["field"]=="*"
@pytest.mark.parametrize("k",ai.KINDS)
def test_demo_reports_verify(k):
    "Every demo report type is labelled demonstration and has no contradicted claims"
    t,m,res=ai.generate(k,eq,rq,tk,"MR-001"); assert m=="Demonstration" and not any(r[1] in("Contradicted","Unsupported") for r in res)
def test_live_unavailable(monkeypatch):
    "Live generation refused without API key"; monkeypatch.delenv("OPENAI_API_KEY",raising=False)
    with pytest.raises(RuntimeError): ai.generate("Management summary",eq,rq,tk,use_live=True)
def test_live_output_hallucination_flagged():
    "Fake LLM claiming completion/repair is flagged by deterministic verifier"
    llm=lambda *a,**k:"MR-001 was completed.\nEQ-001 was repaired.\nEQ-077 failed."
    t,m,res=ai.generate("Maintenance activity summary",eq,rq,tk,"MR-001",True,llm); assert m=="Live AI" and [r[1] for r in res]==["Contradicted","Unsupported","Unsupported"]
def test_troubleshooting_states_unknowns():
    "Troubleshooting demo states root cause not established"
    t,_,_=ai.generate("Troubleshooting report",eq,rq,tk,"MR-001"); assert "Root cause has not yet been established." in t and "Not recorded in the available source information" in t
def _rep(c,body,status=None,who="rev1"):
    i=w.create_report(c,"T",body,"Demonstration"); w.submit(c,i)
    if status: w.review(c,i,status,who,"ok")
    return i
def test_export_draft_labelled(c):
    "Draft export carries DRAFT label"; i=_rep(c,"MR-001 on EQ-001: request status Open.")
    assert ex.payload(c.execute("select * from reports").fetchone(),eq,rq,tk)["head"].startswith("DRAFT")
@pytest.mark.parametrize("fmt,magic",[("pdf",b"%PDF"),("docx",b"PK"),("xlsx",b"PK")])
def test_export_formats(c,fmt,magic):
    "Approved report exports to each format"; i=_rep(c,"MR-001 on EQ-001: request status Open.","Approved"); assert ex.export(c,i,fmt,eq,rq,tk)[:4].startswith(magic)
def test_export_contents_approved(c):
    "Approved export includes reference, review outcome, verification"
    from docx import Document
    i=_rep(c,"MR-001 on EQ-001: request status Open.","Approved"); d=Document(io.BytesIO(ex.export(c,i,"docx",eq,rq,tk))); t="\n".join(p.text for p in d.paragraphs)
    assert "APPROVED REPORT" in t and i in t and "rev1" in t and "[Supported]" in t
def test_cannot_approve_flawed(c):
    "Approval blocked for contradicted report"
    i=_rep(c,"MR-001 was completed.")
    res=[v[1] for v in ai.validate_output("MR-001 was completed.",eq,rq,tk)]
    with pytest.raises(PermissionError): w.review(c,i,"Approved","rev1","",res)
def test_reject_and_return(c):
    "Reject and return statuses recorded"
    assert c.execute("select status from reports where id=?",(_rep(c,"x","Rejected"),)).fetchone()[0]=="Rejected"
    assert c.execute("select status from reports where id=?",(_rep(c,"x","Returned for Correction"),)).fetchone()[0]=="Returned for Correction"
def test_audit_events_full_workflow(c):
    "Audit trail covers generation, submit, review and export"
    i=_rep(c,"MR-001 on EQ-001: request status Open.","Approved"); ex.export(c,i,"pdf",eq,rq,tk)
    t={r[0] for r in c.execute("select event_type from audit")}; assert {"REPORT_GENERATED","SUBMITTED","REVIEW_APPROVED","EXPORT"}<=t
def test_audit_no_secrets(c,monkeypatch):
    "API key never appears in audit log"; monkeypatch.setenv("OPENAI_API_KEY","SECRET-PLACEHOLDER-VALUE")
    ai.generate("Management summary",eq,rq,tk); w.audit(c,"X"); assert "SECRET-PLACEHOLDER-VALUE" not in str(c.execute("select * from audit").fetchall())
def test_config_env_example():
    "Example env contains only placeholder"; s=open("../.env.example" if False else ".env.example").read(); assert "your-key-here" in s and "sk-" not in s
def test_gitignore_excludes_secrets(): 
    "Secrets and DB excluded from Git"; s=open(".gitignore").read(); assert ".env" in s and "*.db" in s
def test_e2e_workflow(c):
    "Import->Validate->Generate->Verify->Review->Approve->Export"
    b=rq.to_csv(index=False).encode(); df=imp.read("r.csv",b); imp.record(c,"r.csv",b,"OK"); assert validate(eq,df,tk)
    t,m,res=ai.generate("Maintenance activity summary",eq,df,tk,"MR-001"); i=w.create_report(c,"E2E",t,m); w.submit(c,i)
    w.review(c,i,"Approved","tester1","e2e",[r[1] for r in res]); assert ex.export(c,i,"pdf",eq,df,tk)[:4]==b"%PDF"
def test_streamlit_all_pages_render(tmp_path,monkeypatch):
    "Every page renders in the real Streamlit runtime with no exception"
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv("LABFLOW_DB",str(tmp_path/"a.db")); monkeypatch.delenv("OPENAI_API_KEY",raising=False); at=AppTest.from_file(str(__import__("pathlib").Path(__file__).parent.parent/"app.py"),default_timeout=30).run(); assert not at.exception
    for p in at.sidebar.radio[0].options: at.sidebar.radio[0].set_value(p).run(); assert not at.exception,(p,at.exception)
