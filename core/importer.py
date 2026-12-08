import io, uuid, datetime as dt, pandas as pd
from .data import sha256
from .workflow import audit
MAX=5_000_000
def read(name,b,sheet=None):
    if len(b)>MAX: raise ValueError("File exceeds 5 MB limit")
    ext=name.lower().rsplit(".",1)[-1]
    try:
        if ext=="csv": return pd.read_csv(io.BytesIO(b),dtype=str).fillna("")
        if ext=="xlsx": return pd.read_excel(io.BytesIO(b),sheet_name=sheet or 0,dtype=str).fillna("")
    except Exception as e: raise ValueError(f"Malformed file: {e}")
    raise ValueError("Unsupported file type (use .csv or .xlsx)")
def sheets(b):
    try: return pd.ExcelFile(io.BytesIO(b)).sheet_names
    except Exception as e: raise ValueError(f"Malformed file: {e}")
def inspect_workbook(b):
    x=pd.ExcelFile(io.BytesIO(b)); out=[]
    for s in x.sheet_names:
        d=x.parse(s,dtype=str).fillna(""); out.append(dict(sheet=s,rows=len(d),columns=", ".join(map(str,d.columns))))
    return out
def reconcile_workbook(csvs,xb,sheet_map,keys):
    """csvs: {table: DataFrame}; sheet_map/keys: explicit reviewer choices. Tables without a chosen worksheet are not reconciled."""
    out={}
    for t,A in csvs.items():
        if not sheet_map.get(t) or not keys.get(t): continue
        B=read("workbook.xlsx",xb,sheet_map[t]); out[t]=(A,B,reconcile(A,B,keys[t]))
    return out
def record(c,name,b,outcome):
    n=c.execute("select count(*) from imports").fetchone()[0]; run="RUN-"+uuid.uuid4().hex[:6].upper(); v=f"DSV-{n+1}"
    c.execute("insert into imports values(?,?,?,?,?,?,?,?)",(run,v,name,name.rsplit(".",1)[-1].lower(),len(b),sha256(b),dt.datetime.now().isoformat(timespec="seconds"),outcome)); audit(c,"IMPORT",run,f"{name} {v} {outcome}"); return run,v
def reconcile(a,b,key):
    ia,ib=a.drop_duplicates(key).set_index(key),b.drop_duplicates(key).set_index(key); out=[]
    for k in ia.index.difference(ib.index): out.append(dict(key=k,field="*",a="present",b="missing"))
    for k in ib.index.difference(ia.index): out.append(dict(key=k,field="*",a="missing",b="present"))
    for k in ia.index.intersection(ib.index):
        for col in ia.columns.intersection(ib.columns):
            if ia.at[k,col]!=ib.at[k,col]: out.append(dict(key=k,field=col,a=ia.at[k,col],b=ib.at[k,col]))
    return out
def resolve(a,b,key,disc,choices):
    if any((d["key"],d["field"]) not in choices for d in disc): raise ValueError("Unresolved discrepancies: no source overrides another automatically")
    for d in disc:
        ok={"keep","drop"} if d["field"]=="*" else {"a","b"}
        if choices[(d["key"],d["field"])] not in ok: raise ValueError(f"Explicit reviewer decision required for {d['key']}.{d['field']}")
    rows={k:r.to_dict() for k,r in a.drop_duplicates(key).set_index(key).iterrows()}
    for k,r in b.drop_duplicates(key).set_index(key).iterrows(): rows.setdefault(k,r.to_dict())
    for d in disc:
        k,f,ch=d["key"],d["field"],choices[(d["key"],d["field"])]
        if f=="*":
            if ch=="drop": rows.pop(k,None)
        else: rows[k][f]=d["a"] if ch=="a" else d["b"]
    return pd.DataFrame([{key:k,**v} for k,v in rows.items()])
