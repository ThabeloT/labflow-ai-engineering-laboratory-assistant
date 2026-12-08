import json, pathlib, datetime as dt, pytest
R=[]
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item,call):
    r=(yield).get_result()
    if r.when=="call" or (r.when=="setup" and r.failed):
        R.append(dict(id=item.name,expected=(getattr(item.function,"__doc__",None) or "assertions hold").strip(),actual="as expected" if r.passed else str(r.longrepr)[-400:],result="PASS" if r.passed else "FAIL"))
def pytest_sessionfinish(session):
    import os
    if os.getenv('LABFLOW_WRITE_EVIDENCE')!='1': return   # evidence files are written only when explicitly requested
    d=pathlib.Path(__file__).parent/"docs"; d.mkdir(exist_ok=True); ts=dt.datetime.now().isoformat(timespec="seconds")
    (d/"test_evidence.json").write_text(json.dumps(R,indent=1))
    with open(d/"test_evidence_history.jsonl","a") as f: f.write(json.dumps(dict(run=ts,results=R))+"\n")
    n=sum(x["result"]=="PASS" for x in R)
    (d/"test_results_table.md").write_text(f"# Testing report\n\nRun {ts}: **{n}/{len(R)} PASS**. Failed-run evidence is preserved in test_evidence_history.jsonl.\n\n|Test|Expected|Actual|Result|\n|-|-|-|-|\n"+"".join(f"|{x['id']}|{x['expected'][:90]}|{x['actual'][:70].replace(chr(10),' ')}|{x['result']}|\n" for x in R))
