import os, pandas as pd, streamlit as st
from dotenv import load_dotenv
from core.validation import validate, overdue
from core.data import sha256
from core import workflow as w, importer as imp, ai, export as ex, models, store, dataset_map
from core.data import AS_OF
load_dotenv(); st.set_page_config("LabFlow AI",layout="wide"); c=w.conn(); S=st.session_state
vid,T=store.load_active(c); eq,rq,tk,log=T["equipment"],T["requests"],T["tasks"],T["logs"]; live=ai.live_available()
P=["Executive Dashboard","Equipment Register","Maintenance Requests","Maintenance Logs","Task Tracker","Data Import","Data Validation","AI Report Generator","Troubleshooting Assistant","Report Verification","Human Review and Approval","Report Archive","Audit Trail","Settings and Help"]
page=st.sidebar.radio("LabFlow AI - AELS",P); st.sidebar.caption(f"Active dataset: {vid}\n\n{store.reason(c,vid)}\n\nLive AI: {'available' if live else 'unavailable (demonstration mode only)'}\n\nFictional data only.")
st.title(page)
PUBLIC=ai.public_demo()
if PUBLIC: st.warning("Public demonstration: fictional data only. Live OpenAI integration is untested and is not enabled here. There is no authentication: all visitors share one temporary dataset, set of reports and audit trail, and storage may reset at any time. Do not enter real or confidential information.")
if "flash" in S: st.success(S.pop("flash"))
def flt(df,col): v=st.selectbox(f"Filter {col}",["All"]+sorted(df[col].unique()),key=page+col); return df if v=="All" else df[df[col]==v]
def cols(df): return pd.DataFrame(df.columns.astype(str),columns=["columns"])
def gen(kinds):
    kind=st.selectbox("Report type",kinds); rid=st.selectbox("Scope",["All records"]+list(rq.request_id)); rid=None if rid=="All records" else rid
    use=st.checkbox("Use live AI",disabled=not live,help="Requires OPENAI_API_KEY in environment")
    if st.button("Generate draft"):
        try: S.gen=(kind,)+ai.generate(kind,eq,rq,tk,rid,use)+(vid,); w.audit(c,"GENERATE",vid,f"{kind} {S.gen[2]}")
        except Exception as e: st.error(str(e))
    if "gen" in S:
        k,t,m,res,gv=S.gen; getattr(st,'success' if m=='Live AI' else 'warning')(f"Mode: {m} - DRAFT, not approved. Generated and verified against dataset {gv}.")
        if gv!=vid: st.warning(f"The active dataset is now {vid}, but this draft was generated against {gv}. Saving keeps it tied to {gv}; regenerate to use {vid}.")
        t2=st.text_area("Draft text",t,height=200); GT=store.get_version(c,gv)
        st.dataframe(pd.DataFrame(ai.validate_output(t2,GT["equipment"],GT["requests"],GT["tasks"]),columns=["Statement","Result","Explanation","Source"]))
        if st.button("Save as draft and submit for review"): i=store.save_report(c,k,t2,m,gv,res if t2==t else None); st.success(f"Saved {i} (verified against dataset {gv}). Generation-time source version retained.")
if page=="Executive Dashboard":
    n=rq.status.value_counts(); rp=pd.read_sql("select status from reports",c)
    for col,(a,b) in zip(st.columns(9),[("Equipment",len(eq)),("Requests",len(rq)),("Open",n.get("Open",0)),("In progress",n.get("In Progress",0)),("Completed",n.get("Completed",0)),("Outstanding tasks",int((tk.status!="Completed").sum())),("Overdue",overdue(tk)),("Awaiting review",int((rp.status=="Pending Review").sum())),("Approved",int((rp.status=="Approved").sum()))]): col.metric(a,b)
    st.caption(f"Overdue calculations use the fixed reporting date {AS_OF}."); st.bar_chart(n); st.dataframe(rq)
elif page=="Equipment Register": st.dataframe(flt(eq,"status"))
elif page=="Maintenance Requests": st.dataframe(flt(rq,"status"))
elif page=="Maintenance Logs":
    if len(log): st.dataframe(log)
    else: st.info("No log entries imported.")
elif page=="Task Tracker": st.metric("Overdue",overdue(tk)); st.caption(f"Reporting date: {AS_OF} (fixed)"); st.dataframe(flt(tk,"status"))
elif page=="Data Import":
    st.subheader("Bundled fictional sample data")
    SD=os.path.join(os.path.dirname(os.path.abspath(__file__)),"sample_data")
    for lbl,fn in [("Load bundled sample workbook","LabFlow_AI_Fictional_Operations_Dataset.xlsx"),("Load bundled defect-injected workbook (3 deliberate defects)","LabFlow_AI_DEFECTS_demo.xlsx")]:
        if os.path.exists(os.path.join(SD,fn)) and st.button(lbl,key="s_"+fn):
            sb=open(os.path.join(SD,fn),"rb").read()
            try: stabs,_n=dataset_map.parse_workbook(sb); run,v=store.import_workbook(c,fn,sb,stabs); S.flash=f"Loaded {fn}: {run} / {v}. Original file preserved unmodified."; st.rerun()
            except ValueError as e: st.error(str(e))
    if PUBLIC: st.info("Uploads are disabled in the public demonstration. Use the bundled sample files above."); st.stop()
    st.subheader("Import the LabFlow Phase 2 workbook")
    st.caption("Reads the four operational sheets (Equipment Register, Maintenance Requests, Maintenance Log, Task Tracker) using a fixed header mapping. Read Me, QA Test Cases and Email Scenarios are reference sheets and are not imported.")
    wf=st.file_uploader("LabFlow workbook (.xlsx, max 5 MB)",type=["xlsx"],key="wb")
    if wf:
        wb=wf.getvalue(); tabs=None
        try:
            if len(wb)>imp.MAX: raise ValueError("File exceeds 5 MB limit")
            tabs,notes=dataset_map.parse_workbook(wb)
        except ValueError as e:
            k=(wf.name,sha256(wb)); rej=S.setdefault("rej",set())
            if k not in rej: rej.add(k); store.record_rejection(c,wf.name,wb,str(e))
            st.error(str(e))
        if tabs:
            st.dataframe(pd.DataFrame([dict(table=t,worksheet=dataset_map.SHEETS[t][0],rows=len(d)) for t,d in tabs.items()]))
            errs=[dict(table=t,**e) for t,d in tabs.items() for e in models.blocking_errors(d,t)]; warns=[dict(table=t,**x) for t,d in tabs.items() for x in models.warnings(d,t)]
            if errs: st.error(f"{len(errs)} blocking error(s): the workbook cannot be imported until corrected."); st.dataframe(pd.DataFrame(errs))
            if warns or notes: st.warning(f"{len(warns)+len(notes)} non-blocking warning(s): import is allowed."); st.dataframe(pd.DataFrame(warns+[dict(table="-",row="-",field="-",message=x) for x in notes]))
            if not errs and not warns and not notes: st.success("No blocking errors or warnings.")
            if st.button("Import workbook (creates a new dataset version)",disabled=bool(errs)):
                try: run,v=store.import_workbook(c,wf.name,wb,tabs,"OK" if not warns else f"OK with {len(warns)} warnings"); S.flash=f"Imported workbook {wf.name}: {run} / {v}. Original file preserved unmodified."; st.rerun()
                except ValueError as e: st.error(str(e))
    st.subheader("Import a single table (CSV or Excel)")
    kind=st.selectbox("Import as",list(store.TABLES)); f=st.file_uploader("CSV or Excel (max 5 MB)",type=["csv","xlsx"],key="imp")
    if f:
        b=f.getvalue(); df=None
        try:
            sh=imp.sheets(b) if f.name.lower().endswith("xlsx") else None
            sh=st.selectbox("Worksheet",sh) if sh else None; df=imp.read(f.name,b,sh)
        except ValueError as e:
            k=(f.name,sha256(b)); rej=S.setdefault("rej",set())
            if k not in rej: rej.add(k); store.record_rejection(c,f.name,b,str(e))
            st.error(str(e))
        if df is not None:
            st.dataframe(df.head(20)); st.dataframe(df.dtypes.astype(str).to_frame("type")); errs=models.blocking_errors(df,kind); warns=models.warnings(df,kind)
            if errs: st.error(f"{len(errs)} blocking error(s): this file cannot be imported until corrected. Invalid records can never become the active dataset."); st.dataframe(pd.DataFrame(errs))
            if warns: st.warning(f"{len(warns)} non-blocking warning(s): import is allowed; these are reported again in Data Validation."); st.dataframe(pd.DataFrame(warns))
            if not errs and not warns: st.success("No blocking errors or warnings.")
            if st.button("Import (creates a new dataset version)",disabled=bool(errs)):
                try: run,v=store.import_table(c,f.name,b,kind,df,"OK" if not warns else f"OK with {len(warns)} warnings"); S.flash=f"Imported {f.name} as {kind}: {run} / {v}. Original file preserved unmodified."; st.rerun()
                except ValueError as e: st.error(str(e))
    st.subheader("Reconcile CSV files against an Excel workbook")
    st.caption("Every worksheet is listed. You choose which worksheet matches each CSV, the key column, and a decision for every discrepancy. Nothing is pre-selected.")
    xf=st.file_uploader("Excel workbook",type=["xlsx"],key="rx")
    if xf:
        xb=xf.getvalue()
        try: info=imp.inspect_workbook(xb)
        except Exception as e: info=None; st.error(f"Malformed workbook: {e}")
        if info:
            st.dataframe(pd.DataFrame(info)); sheets=[i["sheet"] for i in info]; PH="— select —"; files=[("workbook "+xf.name,xb)]; files[0]=(xf.name,xb); updates={}; ready=True; any_disc=False
            for t in store.TABLES:
                cf=st.file_uploader(f"CSV for {t}",type=["csv"],key="rc"+t)
                if not cf: continue
                try: A=imp.read(cf.name,cf.getvalue())
                except ValueError as e: st.error(str(e)); ready=False; continue
                files.append((cf.name,cf.getvalue())); sh=st.selectbox(f"Worksheet matching {t}",[PH]+sheets,key="rs"+t)
                if sh==PH: st.warning(f"No worksheet chosen for {t}: not reconciled"); ready=False; continue
                B=imp.read(xf.name,xb,sh); common=[x for x in A.columns if x in B.columns]; key=st.selectbox(f"Key column for {t}",[PH]+common,key="rk"+t)
                if key==PH: ready=False; continue
                D=imp.reconcile(A,B,key); st.write(f"{t}: {len(D)} discrepancies between {cf.name} and worksheet '{sh}'")
                if not D: continue
                any_disc=True; st.dataframe(pd.DataFrame(D)); ch={}
                for d in D:
                    opts=[PH,"keep","drop"] if d["field"]=="*" else [PH,"a","b"]
                    v=st.selectbox(f"Decision {t}: {d['key']} / {d['field']} (a=CSV '{d['a']}', b=Excel '{d['b']}')",opts,key=f"dec{t}{d['key']}{d['field']}")
                    ch[(d["key"],d["field"])]=v
                    if v==PH: ready=False
                if all(v!=PH for v in ch.values()): updates[t]=imp.resolve(A,B,key,D,ch)
            if any_disc and st.button("Apply approved resolution (creates a new dataset version)",disabled=not(ready and updates)):
                v=store.apply_reconciliation(c,files,updates,"reviewer-approved"); S.flash=f"Reconciliation applied to {sorted(updates)}: new active dataset {v}. Source files preserved."; st.rerun()
elif page=="Data Validation":
    F=validate(eq,rq,tk)
    if F: st.dataframe(flt(pd.DataFrame(F),"severity"))
    else: st.success("No findings")
    if st.button("Record validation run in audit trail"): w.audit(c,"VALIDATION_RUN",vid,f"{len(F)} findings"); st.success("Recorded")
elif page=="AI Report Generator": gen([k for k in ai.KINDS if k!="Troubleshooting report"])
elif page=="Troubleshooting Assistant": gen(["Troubleshooting report"])
elif page=="Report Verification":
    r=pd.read_sql("select * from reports",c)
    if r.empty: st.info("No reports yet.")
    else:
        i=st.selectbox("Report",r.id); body=r[r.id==i].body.iloc[0]; sv,ST=store.tables_for(c,i); st.write(f"Verified against the report's source dataset {sv} (active dataset: {vid})")
        st.dataframe(pd.DataFrame(ai.validate_output(body,ST["equipment"],ST["requests"],ST["tasks"]),columns=["Statement","Result","Explanation","Source"]))
        st.caption("Stored verification snapshots"); st.dataframe(pd.read_sql("select snapshot_id,stage,dataset_version,created from report_snapshots where report_id=?",c,params=(i,)))
elif page=="Human Review and Approval":
    r=pd.read_sql("select id,title,mode,status,reviewer,comment,decided,created from reports",c); st.dataframe(r)
    if len(r):
        i=st.selectbox("Report",r.id); body=pd.read_sql("select body from reports where id=?",c,params=(i,)).body.iloc[0]; st.text(body)
        sv,ST=store.tables_for(c,i); res=[v[1] for v in ai.validate_output(body,ST["equipment"],ST["requests"],ST["tasks"])]; st.write(f"Verification against the report's source dataset {sv} (active dataset: {vid}):",res)
        who=st.text_input("Reviewer ID"); cm=st.text_input("Comment")
        for d in("Approved","Rejected","Returned for Correction"):
            if st.button(d):
                try: v=store.decide(c,i,d,who,cm); S.flash=f"{i}: {d} by {who} (verified against dataset {v})"; st.rerun()
                except PermissionError as e: st.error(str(e))
elif page=="Report Archive":
    r=pd.read_sql("select id,title,mode,status,reviewer,decided,created from reports",c)
    if r.empty: st.info("No archived reports.")
    else:
        st.dataframe(flt(r,"status")); i=st.selectbox("Report",r.id); fm=st.selectbox("Format",["pdf","docx","xlsx"])
        if st.button("Prepare export"):
            try: S.exp=(f"{i}.{fm}",ex.export_report(c,i,fm))
            except ValueError as e: st.error(str(e))
        if "exp" in S: st.download_button("Download "+S.exp[0],S.exp[1],S.exp[0])
elif page=="Audit Trail":
    st.dataframe(pd.read_sql("select * from audit order by ts desc, rowid desc",c)); st.subheader("Imports"); st.dataframe(pd.read_sql("select * from imports",c))
    st.subheader("Dataset versions"); st.dataframe(pd.read_sql("select * from dataset_versions",c)); st.subheader("Preserved original files"); st.dataframe(pd.read_sql("select run_id,filename,ftype,size,sha256,stored_path,ts from uploaded_files",c))
else:
    st.write("Live AI:","available" if live else "unavailable - set OPENAI_API_KEY in .env (never commit it)"); st.write("Model:",os.getenv("OPENAI_MODEL","gpt-4o-mini"),"| DB:",os.getenv("LABFLOW_DB","labflow.db"),"| Uploads:",os.getenv("LABFLOW_UPLOADS","uploads"))
    st.dataframe(pd.read_sql("select * from schema_migrations",c))
    st.markdown("Fictional data only. No equipment control, email sending, compliance or production-security claims. SQLite is local-demo storage only.")
