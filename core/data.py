import os, hashlib, pandas as pd
STATUSES={"Open","In Progress","Completed"}
AS_OF=os.getenv("LABFLOW_AS_OF","2026-12-06")   # fixed reporting date for overdue calculations (owner decision)
def sha256(b: bytes)->str: return hashlib.sha256(b).hexdigest()
def synthetic():
    """SYNTHETIC demo data (not the supplied LabFlow dataset)."""
    eq=pd.DataFrame({"equipment_id":["EQ-001","EQ-002","EQ-003"],"name":["Tensile Tester","Curing Oven","Balance"],"status":["Operational","Under Maintenance","Operational"]})
    rq=pd.DataFrame({"request_id":["MR-001","MR-002","MR-003"],"equipment_id":["EQ-001","EQ-002","EQ-009"],"status":["Open","In Progress","Completed"],"description":["Drift in load cell reading","Heater fault","Display error"]})
    tk=pd.DataFrame({"task_id":["T-1","T-2","T-3"],"request_id":["MR-001","MR-002","MR-002"],"status":["Open","In Progress","Completed"],"due_date":["2026-11-01","2026-12-20",""]})
    return eq,rq,tk
def synthetic_log():
    return pd.DataFrame({"log_id":["L-1","L-2"],"equipment_id":["EQ-001","EQ-002"],"request_id":["MR-001","MR-002"],"date":["2026-11-05","2026-11-20"],"entry":["Technician inspected load cell; no fault recorded","Heater element inspection scheduled"]})
