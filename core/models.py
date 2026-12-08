import re
from pydantic import BaseModel, Field, ValidationError, field_validator
# Identifier formats. FIRST pattern per table = fitted to the Phase 2 workbook (inspection report).
# SECOND pattern = legacy synthetic demo data / baseline tests; it never matches real-dataset IDs and keeps the baseline valid.
ID_PATTERNS={"equipment":[r"^[A-Z0-9]{3}-\d{3}$",r"^EQ-\d+$"],"requests":[r"^LF-\d{4}-\d{3}$",r"^MR-\d+$"],"tasks":[r"^TASK-\d{3}$",r"^T-\d+$"],"logs":[r"^LOG-\d{3}$",r"^L-\d+$"]}
def _idcheck(kind,v):
    if not any(re.match(p,v) for p in ID_PATTERNS[kind]): raise ValueError(f"'{v}' does not match the expected {kind} identifier format ({ID_PATTERNS[kind][0]})")
    return v
class Equipment(BaseModel):
    equipment_id: str; name: str = ""; status: str = ""; department: str = ""; description: str = ""; acquisition_date: str = ""; next_service_review: str = ""; location: str = ""; purpose: str = ""
    @field_validator("equipment_id")
    @classmethod
    def _v(cls,v): return _idcheck("equipment",v)
class Request(BaseModel):
    request_id: str; equipment_id: str = ""; status: str = ""; description: str = ""; date_reported: str = ""; reported_by: str = ""; category: str = ""; initial_observations: str = ""; priority: str = ""; root_cause: str = ""; recommended_next_step: str = ""
    @field_validator("request_id")
    @classmethod
    def _v(cls,v): return _idcheck("requests",v)
class Task(BaseModel):
    task_id: str; request_id: str = ""; status: str = ""; due_date: str = ""; equipment_id: str = ""; description: str = ""; assigned_role: str = ""; blocker: str = ""; notes: str = ""
    @field_validator("task_id")
    @classmethod
    def _v(cls,v): return _idcheck("tasks",v)
class Log(BaseModel):
    log_id: str; date: str = ""; request_id: str = ""; equipment_id: str = ""; activity: str = ""; findings: str = ""; recorded_by: str = ""; action_taken: str = ""; status: str = ""; entry: str = ""
    @field_validator("log_id")
    @classmethod
    def _v(cls,v): return _idcheck("logs",v)
MODELS={"equipment":Equipment,"requests":Request,"tasks":Task,"logs":Log}
CORE={"equipment":{"equipment_id","name","status"},"requests":{"request_id","equipment_id","status","description"},"tasks":{"task_id","request_id","status","due_date"},"logs":{"log_id"}}
def check_rows(df,kind):
    errs=[]
    for i,r in enumerate(df.to_dict("records")):
        try: MODELS[kind](**{k:str(v) for k,v in r.items()})
        except ValidationError as e: errs.append(dict(row=i+2,field=str(e.errors()[0]["loc"][0]),error=e.errors()[0]["msg"]))
    return errs
KEY={"equipment":"equipment_id","requests":"request_id","tasks":"task_id","logs":"log_id"}
STATUSES={"Open","In Progress","Completed"}
def blocking_errors(df,kind):
    """Errors that make a file unfit to become the active dataset: missing/invalid/duplicate identifiers, empty file."""
    k=KEY[kind]
    if k not in df.columns: return [dict(row="-",field=k,error="required identifier column is missing")]
    if len(df)==0: return [dict(row="-",field=k,error="file contains no records")]
    e=check_rows(df,kind)
    for i,v in df[k][df[k].duplicated(keep=False)].items(): e.append(dict(row=i+2,field=k,error=f"duplicate identifier {v}"))
    return e
def warnings(df,kind):
    """Non-blocking issues, also reported by the validation engine after import. Status comparison is case-insensitive."""
    k=KEY[kind]; known=set(MODELS[kind].model_fields); w=[]; ok={s.lower() for s in STATUSES}
    for c in df.columns:
        if c not in known: w.append(dict(row="-",field=c,message="unrecognised column (kept as supplied)"))
    for c in sorted(CORE[kind]-set(df.columns)): w.append(dict(row="-",field=c,message="expected column absent"))
    for i,r in df.iterrows():
        for c in known&set(df.columns):
            if c!=k and str(r[c]).strip()=="": w.append(dict(row=i+2,field=c,message="blank value"))
        if kind in("requests","tasks") and "status" in df.columns and str(r["status"]).strip() and str(r["status"]).strip().lower() not in ok: w.append(dict(row=i+2,field="status",message=f"status '{r['status']}' is not Open/In Progress/Completed"))
    return w
