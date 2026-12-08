"""Local persistence: immutable dataset versions, preserved original uploads, verification snapshots."""
import os, re, json, uuid, datetime as dt, pandas as pd
from .data import synthetic, synthetic_log, sha256
from .workflow import audit, create_report, submit, review
from . import ai, models
TABLES=("equipment","requests","tasks","logs")
now=lambda: dt.datetime.now().isoformat(timespec="seconds")
def uploads_dir():
    d=os.getenv("LABFLOW_UPLOADS","uploads"); os.makedirs(d,exist_ok=True); return d
def _pack(df): df=df.astype(str); return json.dumps({"columns":list(df.columns),"records":df.to_dict("records")})
def _unpack(s): j=json.loads(s); return pd.DataFrame(j["records"],columns=j["columns"]).astype(str)
def new_version(c,tables,reason,run_id=None,parent=None):
    vid=f"DSV-{c.execute('select count(*) from dataset_versions').fetchone()[0]+1}"
    c.execute("insert into dataset_versions values(?,?,?,?,?)",(vid,now(),reason,run_id,parent))
    for t,df in tables.items():
        p=_pack(df); c.execute("insert into dataset_tables values(?,?,?,?,?)",(vid,t,p,len(df),sha256(p.encode())))
    c.execute("insert or replace into app_state values('active_version',?)",(vid,)); c.commit(); return vid
_CANON={"open":"Open","in progress":"In Progress","completed":"Completed"}
def _canon(t,df):
    """Equivalent request/task/log statuses (e.g. 'In progress' vs 'In Progress') are compared consistently; stored rows keep the values as supplied."""
    if t in("requests","tasks","logs") and "status" in df.columns: df=df.assign(status=df["status"].map(lambda v:_CANON.get(str(v).strip().lower(),v)))
    return df
def get_version(c,vid): return {r["table_name"]:_canon(r["table_name"],_unpack(r["rows_json"])) for r in c.execute("select * from dataset_tables where version_id=?",(vid,))}
def reason(c,vid): r=c.execute("select reason from dataset_versions where version_id=?",(vid,)).fetchone(); return r[0] if r else ""
def active_id(c): r=c.execute("select value from app_state where key='active_version'").fetchone(); return r[0] if r else None
def load_active(c):
    v=active_id(c)
    if v is None:
        e,r,t=synthetic(); v=new_version(c,{"equipment":e,"requests":r,"tasks":t,"logs":synthetic_log()},"Initial SYNTHETIC demonstration data (fictional)"); audit(c,"DATASET_SEEDED",v,"synthetic")
    return v,get_version(c,v)
def save_version_with(c,updates,why,run_id=None):
    b,base=load_active(c); base.update(updates); return new_version(c,base,why,run_id,b)
def store_upload(c,name,b,run_id):
    if c.execute("select 1 from uploaded_files where run_id=?",(run_id,)).fetchone(): raise FileExistsError(f"Run {run_id} already has a preserved original file")
    h=sha256(b); safe=re.sub(r"[^A-Za-z0-9._-]","_",os.path.basename(name)); path=os.path.join(uploads_dir(),f"{run_id}__{safe}")
    with open(path,"xb") as f: f.write(b)          # exclusive create: never overwrites an existing file
    os.chmod(path,0o444)
    c.execute("insert into uploaded_files values(?,?,?,?,?,?,?)",(run_id,name,name.rsplit(".",1)[-1].lower(),len(b),h,path,now())); c.commit(); return path
def read_upload(c,run_id):
    r=c.execute("select stored_path,sha256 from uploaded_files where run_id=?",(run_id,)).fetchone(); b=open(r["stored_path"],"rb").read()
    if sha256(b)!=r["sha256"]: raise ValueError("Stored file no longer matches its recorded SHA-256")
    return b
def _rid(): return "RUN-"+uuid.uuid4().hex[:6].upper()
def _imp(c,run,vid,name,b,outcome): c.execute("insert into imports values(?,?,?,?,?,?,?,?)",(run,vid,name,name.rsplit(".",1)[-1].lower(),len(b),sha256(b),now(),outcome))
def _gate(df,table):
    e=models.blocking_errors(df,table)
    if e: raise ValueError(f"Import blocked: {len(e)} blocking error(s) in {table} (first: row {e[0]['row']} {e[0]['field']}: {e[0]['error']})")
def import_table(c,name,b,table,df,outcome="OK"):
    _gate(df,table); run=_rid(); store_upload(c,name,b,run); vid=save_version_with(c,{table:df},f"Import {name} as {table}",run); _imp(c,run,vid,name,b,outcome); c.commit(); audit(c,"IMPORT",run,f"{name} {table} {vid} {outcome}"); return run,vid
def import_workbook(c,name,b,tables,outcome="OK"):
    """Import all four operational sheets of the Phase 2 workbook as ONE new dataset version (each table passes the same gate)."""
    for t,df in tables.items(): _gate(df,t)
    run=_rid(); store_upload(c,name,b,run); vid=save_version_with(c,tables,f"Import workbook {name} ("+", ".join(f"{t}: {len(d)}" for t,d in tables.items())+")",run); _imp(c,run,vid,name,b,outcome); c.commit(); audit(c,"IMPORT",run,f"{name} workbook {vid} {outcome}"); return run,vid
def record_rejection(c,name,b,why):
    run=_rid(); _imp(c,run,None,name,b,"REJECTED: "+why); c.commit(); audit(c,"IMPORT_REJECTED",run,f"{name}: {why}"); return run
def apply_reconciliation(c,files,updates,note=""):
    for t,df in updates.items(): _gate(df,t)
    runs=[]
    for name,b in files: r=_rid(); store_upload(c,name,b,r); runs.append(r)
    vid=save_version_with(c,updates,f"Reconciliation ({', '.join(runs)}) {note}".strip(),runs[0])
    for r,(name,b) in zip(runs,files): _imp(c,r,vid,name,b,"RECONCILIATION SOURCE")
    c.commit(); audit(c,"RECONCILE",vid,f"{sorted(updates)} from {runs}"); return vid
def snapshot(c,rid,stage,body,vid,results):
    sid="SNAP-"+uuid.uuid4().hex[:6].upper(); c.execute("insert into report_snapshots values(?,?,?,?,?,?,?)",(sid,rid,stage,vid,sha256(body.encode()),json.dumps(results),now())); c.commit(); return sid
def _results(body,T): return [list(r) for r in ai.validate_output(body,T["equipment"],T["requests"],T["tasks"])]
def report_source(c,rid):
    r=c.execute("select dataset_version from report_snapshots where report_id=? and stage='generation' order by rowid limit 1",(rid,)).fetchone(); return r[0] if r else None
def tables_for(c,rid):
    """Dataset version a report was generated from (falls back to the active one for legacy reports)."""
    s=report_source(c,rid)
    return (s,get_version(c,s)) if s else load_active(c)
def save_report(c,kind,text,mode,dataset_version=None,results=None):
    """dataset_version/results: the generation-time source version and verification evidence; default = currently active dataset."""
    act,TA=load_active(c); vid=dataset_version or act; T=TA if vid==act else get_version(c,vid)
    if not T: raise ValueError(f"Unknown dataset version {vid}")
    res=[list(r) for r in results] if results is not None else _results(text,T)
    i=create_report(c,kind,text,mode); submit(c,i); snapshot(c,i,"generation",text,vid,res); return i
def decide(c,rid,decision,reviewer,comment=""):
    body=c.execute("select body from reports where id=?",(rid,)).fetchone()[0]; vid,T=tables_for(c,rid); res=_results(body,T)
    review(c,rid,decision,reviewer,comment,[x[1] for x in res]); snapshot(c,rid,"review",body,vid,res); return vid
