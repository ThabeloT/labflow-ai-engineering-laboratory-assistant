import os, json
from .verify import verify, limitations, coverage_findings
KINDS=["Maintenance activity summary","Troubleshooting report","Outstanding maintenance report","Management summary","Technical email draft"]
SYSTEM=("You write engineering laboratory reports ONLY from the JSON records supplied. Never invent diagnoses, root causes, repairs, calibration results, "
 "measurements, inspections or approvals. When information is missing write exactly: Not recorded in the available source information. "
 "Never describe Open or In Progress items as Completed; keep equipment, request, task and approval statuses distinct. "
 "Start every factual line with its record ID (equipment, request or task ID). State every recorded information gap or task blocker exactly as written in the records. The output is a DRAFT.")
def public_demo(): return os.getenv("LABFLOW_PUBLIC_DEMO","")=="1"
def live_available(): return bool(os.getenv("OPENAI_API_KEY")) and not public_demo()   # live AI is always off in the public demonstration
def context(eq,rq,tk,rid=None):
    if rid:
        r=rq[rq.request_id==rid]; return r,eq[eq.equipment_id.isin(r.equipment_id)],tk[tk.request_id==rid]
    return rq,eq,tk
def demo(kind,eq,rq,tk,rid=None):
    r,e,t=context(eq,rq,tk,rid); L=[]
    r0=r
    if kind=="Outstanding maintenance report": r=r[r.status!="Completed"]; t=t[t.status!="Completed"]
    lim=limitations(r,t)
    if kind=="Technical email draft": L.append("Dear Colleague,")
    for _,x in r.iterrows():
        L.append(f"{x.request_id} on {x.equipment_id}: request status {x.status}. {x.description}.")
        L+=[f"{x.request_id} recorded limitation: {s}." for ref,s in lim.get(x.request_id,[]) if ref==x.request_id]
    if kind=="Outstanding maintenance report" and r.empty:
        for _,x in r0.iterrows(): L.append(f"{x.request_id} on {x.equipment_id}: request status {x.status}. No outstanding maintenance recorded.")
    if kind!="Maintenance activity summary":
        for _,x in e.iterrows(): L.append(f"{x.equipment_id} equipment status: {x.status}.")
    for _,x in t.iterrows():
        bl=[s for ref,s in lim.get(x.request_id,[]) if ref==x.task_id]
        L.append(f"{x.task_id} task status {x.status}, due {x.due_date or 'not recorded'}."+(f" Blocker: {bl[0]}." if bl else ""))
    if kind=="Troubleshooting report": L+=["Root cause has not yet been established.","Diagnostic results: Not recorded in the available source information."]
    if kind=="Management summary": L.append(f"Total requests in scope: {len(r)}.")
    return "\n".join(L)
def live(kind,eq,rq,tk,rid=None,client=None):
    from openai import OpenAI
    r,e,t=context(eq,rq,tk,rid); client=client or OpenAI()
    d=json.dumps(dict(requests=r.to_dict("records"),equipment=e.to_dict("records"),tasks=t.to_dict("records")))
    m=os.getenv("OPENAI_MODEL","gpt-4o-mini")
    return client.chat.completions.create(model=m,messages=[{"role":"system","content":SYSTEM},{"role":"user","content":f"Write a {kind}.\n{d}"}]).choices[0].message.content
def validate_output(text,eq,rq,tk): return [(l,)+verify(l,eq,rq,tk) for l in text.splitlines() if l.strip()]+coverage_findings(text,rq,tk)
def generate(kind,eq,rq,tk,rid=None,use_live=False,llm=None):
    if use_live:
        if not (llm or live_available()): raise RuntimeError("Live AI unavailable: no API key configured")
        text=(llm or live)(kind,eq,rq,tk,rid); mode="Live AI"
    else: text=demo(kind,eq,rq,tk,rid); mode="Demonstration"
    return text,mode,validate_output(text,eq,rq,tk)
