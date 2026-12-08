import pandas as pd
from .data import STATUSES, AS_OF
def validate(eq,rq,tk):
    F=[]
    def add(rule,ref,desc,sev,fix): F.append(dict(finding_id=f"F-{len(F)+1:03d}",source_ref=ref,description=desc,severity=sev,rule=rule,action=fix,review_status="Open"))
    for d,k in((eq,"equipment_id"),(rq,"request_id"),(tk,"task_id")):
        for v in d[k][d[k].duplicated(keep=False)].unique(): add("DUPLICATE_ID",v,f"Duplicate {k} {v}","High","Reconcile duplicate records")
    ids=set(eq.equipment_id); rs=dict(zip(rq.request_id,rq.status))
    for _,r in rq.iterrows():
        if not str(r.equipment_id).strip(): add("MISSING_EQUIPMENT_ID",r.request_id,"Request has no equipment ID","Critical","Supply equipment ID")
        elif r.equipment_id not in ids: add("UNKNOWN_EQUIPMENT",r.request_id,f"Unknown equipment {r.equipment_id}","High","Correct equipment reference")
        if str(r.status).strip().lower() not in {x.lower() for x in STATUSES}: add("INVALID_STATUS",r.request_id,f"Invalid status {r.status}","Medium","Use Open/In Progress/Completed")
    for _,t in tk.iterrows():
        if t.request_id not in rs: add("ORPHAN_TASK",t.task_id,f"Unknown request {t.request_id}","High","Link to valid request")
        elif str(t.status).strip().lower()=="completed" and str(rs[t.request_id]).strip().lower()=="open": add("STATUS_CONFLICT",t.task_id,"Task Completed but request Open","High","Reconcile statuses")
        if not str(t.due_date).strip(): add("MISSING_DUE_DATE",t.task_id,"No due date","Medium","Add due date")
        elif pd.isna(pd.to_datetime(t.due_date,errors="coerce")): add("INVALID_DATE",t.task_id,f"Bad date {t.due_date}","Medium","Fix date")
    return F
def overdue(tk,today=None):
    today=pd.Timestamp(today or AS_OF); d=pd.to_datetime(tk.due_date,errors="coerce")
    return int(((d<today)&(tk.status.str.strip().str.lower()!="completed")).sum())
