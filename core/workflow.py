import os, sqlite3, uuid, datetime as dt
from .migrations import migrate
def conn(path=None):
    c=sqlite3.connect(path or os.getenv("LABFLOW_DB","labflow.db")); c.row_factory=sqlite3.Row
    c.execute("create table if not exists audit(event_id,ts,event_type,ref,detail)")
    c.execute("create table if not exists reports(id,title,body,mode,status,reviewer,comment,decided,created)")
    c.execute("create table if not exists imports(run_id,dataset_version,filename,ftype,size,sha256,ts,outcome)")
    migrate(c)
    return c
def audit(c,typ,ref="",detail=""):
    c.execute("insert into audit values(?,?,?,?,?)",(uuid.uuid4().hex[:8],dt.datetime.now().isoformat(timespec="seconds"),typ,ref,detail)); c.commit()
def create_report(c,title,body,mode):
    i="RPT-"+uuid.uuid4().hex[:6].upper(); c.execute("insert into reports values(?,?,?,?,?,?,?,?,?)",(i,title,body,mode,"Draft",None,None,None,dt.datetime.now().isoformat(timespec="seconds"))); audit(c,"REPORT_GENERATED",i,mode); return i
def submit(c,i): c.execute("update reports set status='Pending Review' where id=?",(i,)); audit(c,"SUBMITTED",i)
def review(c,i,decision,reviewer,comment="",results=()):
    if decision not in("Approved","Rejected","Returned for Correction"): raise ValueError("bad decision")
    if not reviewer.strip(): raise PermissionError("Reviewer ID required")
    if decision=="Approved" and any(r in("Unsupported","Contradicted") for r in results): raise PermissionError("Unresolved unsupported/contradicted claims")
    c.execute("update reports set status=?,reviewer=?,comment=?,decided=? where id=?",(decision,reviewer,comment,dt.datetime.now().isoformat(),i)); audit(c,"REVIEW_"+decision.upper().replace(" ","_"),i,reviewer)
def export_text(c,i):
    r=c.execute("select * from reports where id=?",(i,)).fetchone()
    if r["status"]!="Approved": raise PermissionError("Only approved reports can be exported")
    audit(c,"EXPORT",i); return f"{r['title']} [{i}] APPROVED by {r['reviewer']} at {r['decided']}\n\n{r['body']}"
