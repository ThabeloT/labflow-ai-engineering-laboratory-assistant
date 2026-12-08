import re
from .models import ID_PATTERNS
ORDER=["tasks","requests","logs","equipment"]
TOK={k:re.compile(r"\b(?:"+"|".join(p.strip("^$") for p in ID_PATTERNS[k])+r")\b") for k in ORDER}
STAT=re.compile(r"\b(in progress|open|completed)\b")
def _ids(text):
    """Identifiers by kind, in text order. Formats come from models.ID_PATTERNS; whether an ID is *known* comes from the loaded dataset."""
    used=[]; out={k:[] for k in ORDER}
    for k in ORDER:
        for m in TOK[k].finditer(text):
            if any(m.start()<b and m.end()>a for a,b in used): continue
            used.append((m.start(),m.end())); out[k].append((m.start(),m.group(0)))
    return out
def _n(s): return re.sub(r"\s+"," ",str(s)).strip().lower()
def verify(text,eq,rq,tk,log=()):
    t=text.lower(); ids=_ids(text); eqs=dict(zip(eq.equipment_id,eq.status)); rs=dict(zip(rq.request_id,rq.status)); ts=dict(zip(tk.task_id,tk.status))
    E=[i for _,i in ids["equipment"]]; Rq=[i for _,i in ids["requests"]]; Tk=[i for _,i in ids["tasks"]]
    for e in E:
        if e not in eqs: return "Unsupported",f"Equipment {e} not in register",e
    for r in Rq:
        if r not in rs: return "Unsupported",f"Request {r} not in source",r
    for k in Tk:
        if k not in ts: return "Unsupported",f"Task {k} not in source",k
    claimed={_n(w) for w in STAT.findall(t)}
    for r in Rq:
        if "completed" in t and _n(rs[r])!="completed": return "Contradicted",f"{r} is {rs[r]}, not Completed",r
    if Rq and claimed and claimed.isdisjoint({_n(rs[r]) for r in Rq}|{_n(ts[k]) for k in Tk}): return "Contradicted",f"Recorded status of {', '.join(Rq)} is {', '.join(sorted({rs[r] for r in Rq}))}",Rq[0]
    eqst="|".join(sorted({re.escape(_n(s)) for s in eqs.values() if _n(s)},key=len,reverse=True))
    if Rq and eqst and re.search(eqst,t):
        for r in Rq:
            if _n(rs[r]) not in t: return "Requires Human Review","Equipment status may be substituted for request status",r
    for k in Tk:
        if "completed" in t and _n(ts[k])!="completed": return "Contradicted",f"{k} is {ts[k]}",k
    if E and not Rq and not Tk and claimed:
        st={_n(s) for q,e,s in zip(rq.request_id,rq.equipment_id,rq.status) if e in E}
        if st and claimed.isdisjoint(st): return "Contradicted",f"Recorded request status for {', '.join(E)}: {', '.join(sorted(st))}",E[0]
        if len(st)>1 and claimed<st: return "Partially Supported","Other requests for this equipment have different statuses",E[0]
    if re.search(r"root cause (is|was) |confirmed diagnos|diagnosed as|(failure|fault|defect|cause) (is |was |has been )?confirmed",t): return "Unsupported","No diagnosis recorded in source",""
    if re.search(r"repaired|replaced|calibrated|fixed",t) and not len(log): return "Unsupported","No maintenance log supports completed work",""
    if re.search(r"(diagnostic|data|results?) (was |were )?received",t): return "Unsupported","Receipt of diagnostic info not recorded",""
    if "not recorded in the available source information" in t or "has not yet been established" in t: return "Supported","Explicit unknown-information statement",""
    first=sorted([(p,i) for k in ORDER for p,i in ids[k] if k!="logs"])
    return ("Supported","Matches source records",first[0][1]) if first else ("Requires Human Review","No source reference","")

GAP=re.compile(r"not supplied|not yet|not confirmed|not located|not established|missing|unknown|awaiting|pending|\bno\b[^.;]*\bconfirmed",re.I)
def limitations(rq,tk):
    """{request_id: [(source_ref, text)]}: information gaps recorded in the source (request initial observations, task blockers)."""
    out={}
    if "initial_observations" in rq.columns:
        for _,r in rq.iterrows():
            s=str(r["initial_observations"]).strip().rstrip(".")
            if s and GAP.search(s): out.setdefault(r["request_id"],[]).append((r["request_id"],s))
    if "blocker" in tk.columns:
        for _,t in tk.iterrows():
            b=str(t["blocker"]).strip().rstrip(".")
            if b and GAP.search(b): out.setdefault(t["request_id"],[]).append((t["task_id"],b))
    return out
def _sp(x): return re.sub(r"\s+"," ",x.lower())
def coverage_findings(text,rq,tk):
    """Report-level checks (QA-004). Rows have the same shape as statement rows. Result is Requires Human Review (never blocks approval):
    (a) a limitation recorded in the source for a cited request is not stated (matched on the recorded wording; paraphrases are flagged for a human),
    (b) equipment is cited, requests exist for it, but the report cites no request ID at all."""
    ids=_ids(text); reqs={i for _,i in ids["requests"]}
    reqs|={r for k in {i for _,i in ids["tasks"]} for r in tk.loc[tk.task_id==k,"request_id"]}
    low=_sp(text); rows=[]; L=limitations(rq,tk)
    for rid in sorted(reqs):
        for ref,s in L.get(rid,[]):
            if _sp(s) not in low: rows.append((f'Report-level check: recorded limitation not stated - "{s}"',"Requires Human Review",f"{ref} records this information gap for {rid}; the report does not state it (QA-004)",rid))
    if not reqs:
        for e in dict.fromkeys(i for _,i in ids["equipment"]):
            have=list(rq.loc[rq.equipment_id==e,"request_id"])
            if have: rows.append((f"Report-level check: {e} is cited without any request ID","Requires Human Review",f"Requests recorded for {e}: {', '.join(have)}; the report gives no request traceability (QA-004)",e))
    return rows
