"""Fixed mapping from the LabFlow Phase 2 workbook (sheet + header) to internal tables and fields."""
import io, pandas as pd
SHEETS={
 "equipment":("Equipment Register",{"Equipment ID":"equipment_id","Equipment Name":"name","Department":"department","Description":"description","Acquisition Date":"acquisition_date","Current Status":"status","Next Service / Review":"next_service_review","Location":"location","Purpose":"purpose"}),
 "requests":("Maintenance Requests",{"Request ID":"request_id","Date Reported":"date_reported","Equipment ID":"equipment_id","Reported By":"reported_by","Category":"category","Problem Description":"description","Initial Observations":"initial_observations","Priority":"priority","Status":"status","Root Cause":"root_cause","Recommended Next Step":"recommended_next_step"}),
 "logs":("Maintenance Log",{"Log ID":"log_id","Date":"date","Request ID":"request_id","Equipment ID":"equipment_id","Activity":"activity","Findings / Observations":"findings","Recorded By":"recorded_by","Action Taken":"action_taken","Status":"status"}),
 "tasks":("Task Tracker",{"Task ID":"task_id","Request ID":"request_id","Equipment ID":"equipment_id","Task Description":"description","Assigned Role":"assigned_role","Due Date":"due_date","Status":"status","Dependency / Blocker":"blocker","Notes":"notes"})}
REFERENCE_SHEETS=("Read Me","QA Test Cases","Email Scenarios")   # not imported as operational data
def parse_workbook(b):
    """Return ({table: DataFrame with internal field names}, notes). Raises ValueError listing any missing sheet/header."""
    try: x=pd.ExcelFile(io.BytesIO(b))
    except Exception as e: raise ValueError(f"Malformed workbook: {e}")
    problems=[]; tables={}; notes=[]
    for t,(sheet,m) in SHEETS.items():
        if sheet not in x.sheet_names: problems.append(f"missing worksheet '{sheet}'"); continue
        df=x.parse(sheet,dtype=str).fillna(""); miss=[h for h in m if h not in df.columns]
        if miss: problems.append(f"worksheet '{sheet}' is missing column(s): {', '.join(miss)}"); continue
        extra=[c for c in df.columns if c not in m]
        if extra: notes.append(f"{sheet}: unmapped column(s) kept as supplied: {', '.join(map(str,extra))}")
        tables[t]=df.rename(columns=m)
    if problems: raise ValueError("Workbook does not match the LabFlow Phase 2 layout: "+"; ".join(problems))
    return tables,notes
