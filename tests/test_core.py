import pytest, hashlib, pandas as pd
from core.data import synthetic, sha256
from core.validation import validate, overdue
from core.verify import verify
from core import workflow as w
eq,rq,tk=synthetic()
V=lambda s,log=():verify(s,eq,rq,tk,log)[0]
def test_sha():
    "SHA-256 helper equals hashlib result"
    assert sha256(b"a")==hashlib.sha256(b"a").hexdigest()
def test_validation_rules():
    "Validation finds UNKNOWN_EQUIPMENT and MISSING_DUE_DATE in sample data"
    rules={f["rule"] for f in validate(eq,rq,tk)}; assert {"UNKNOWN_EQUIPMENT","MISSING_DUE_DATE"}<=rules
def test_overdue():
    "Exactly one task overdue as of 2026-12-06"
    assert overdue(tk,"2026-12-06")==1
def test_c1_wrong_equipment():
    "QA1: incorrect equipment ID classed Unsupported"
    assert V("EQ-099 was inspected")=="Unsupported"
def test_c2_diagnosis():
    "QA2: unsupported confirmed diagnosis classed Unsupported"
    assert V("Root cause is a failed sensor on EQ-001")=="Unsupported"
def test_c3_task_completed():
    "QA3: open task described as Completed classed Contradicted"
    assert V("Task T-1 was completed")=="Contradicted"
def test_c4_status_substitution():
    "QA4: equipment status given as request status needs human review"
    assert V("Request MR-001 is Operational")=="Requires Human Review"
def test_c5_request_completed():
    "QA5: open request described as Completed classed Contradicted"
    assert V("Request MR-001 completed")=="Contradicted"
def test_c6_diagnostic_received():
    "QA6: missing diagnostics presented as received classed Unsupported"
    assert V("Diagnostic data was received")=="Unsupported"
def test_c7_repair():
    "QA7: unsupported repair claim classed Unsupported"
    assert V("EQ-001 was repaired")=="Unsupported"
def test_c8_conflict():
    "QA8: conflicting task statuses detected as duplicate-ID finding"
    t=pd.concat([tk,tk.iloc[[0]].assign(status="Completed")])
    assert any(f["rule"]=="DUPLICATE_ID" for f in validate(eq,rq,t))
def test_supported():
    "Correct statement classed Supported"
    assert V("Request MR-001 is Open")=="Supported"
def test_workflow(tmp_path):
    "Approval needs reviewer ID, is blocked by flawed claims, export only after approval, audit rows written"
    c=w.conn(str(tmp_path/"t.db")); i=w.create_report(c,"T","b","Demonstration"); w.submit(c,i)
    with pytest.raises(PermissionError): w.review(c,i,"Approved"," ")
    with pytest.raises(PermissionError): w.review(c,i,"Approved","jo",results=["Contradicted"])
    with pytest.raises(PermissionError): w.export_text(c,i)
    w.review(c,i,"Approved","jo"); assert "APPROVED" in w.export_text(c,i)
    assert c.execute("select count(*) from audit").fetchone()[0]>=4
