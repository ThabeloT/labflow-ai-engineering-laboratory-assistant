import io, json
from .data import sha256
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from openpyxl import Workbook
from .ai import validate_output
from .workflow import audit
def payload(r,eq,rq,tk): return _build(r,validate_output(r["body"],eq,rq,tk))
def _build(r,ver,dsv=None):
    ok=r["status"]=="Approved"
    return dict(head="APPROVED REPORT" if ok else f"DRAFT - NOT APPROVED (status: {r['status']})",ref=r["id"],dataset_version=dsv,title=r["title"],created=r["created"],mode=r["mode"],ver=ver,
      refs=sorted({v[3] for v in ver if v[3]}),
      outcome=f"{r['status']} by {r['reviewer']} at {r['decided']}. Comment: {r['comment'] or '-'}" if r["reviewer"] else "No human review decision recorded.")
def _lines(p):
    return [p["head"],f"Reference: {p['ref']}",f"Dataset version: {p['dataset_version'] or 'not recorded'}",f"Generated: {p['created']} ({p['mode']})","Source references: "+", ".join(p["refs"]),"","Findings:"]+[v[0] for v in p["ver"]]+["","Verification summary:"]+[f"[{v[1]}] {v[0]} - {v[2]}" for v in p["ver"]]+["",f"Human review outcome: {p['outcome']}"]
def to_docx(p):
    d=Document(); d.add_heading(p["title"],0)
    for l in _lines(p): d.add_paragraph(l)
    b=io.BytesIO(); d.save(b); return b.getvalue()
def to_pdf(p):
    b=io.BytesIO(); s=getSampleStyleSheet(); doc=SimpleDocTemplate(b,pagesize=A4)
    doc.build([Paragraph(p["title"],s["Title"])]+[x for l in _lines(p) for x in (Paragraph(l.replace("&","&amp;").replace("<","&lt;") or "&nbsp;",s["Normal"]),Spacer(1,3))]); return b.getvalue()
def to_xlsx(p):
    w=Workbook(); a=w.active; a.title="Summary"
    for row in [("Status",p["head"]),("Reference",p["ref"]),("Dataset version",p["dataset_version"] or "not recorded"),("Generated",p["created"]),("Mode",p["mode"]),("Review outcome",p["outcome"])]: a.append(row)
    v=w.create_sheet("Verification"); v.append(["Statement","Result","Explanation","Source ref"])
    for x in p["ver"]: v.append(list(x))
    b=io.BytesIO(); w.save(b); return b.getvalue()
def export(c,rid,fmt,eq,rq,tk):
    r=c.execute("select * from reports where id=?",(rid,)).fetchone()
    if r is None: raise KeyError(rid)
    p=payload(r,eq,rq,tk); data={"docx":to_docx,"pdf":to_pdf,"xlsx":to_xlsx}[fmt](p); audit(c,"EXPORT",rid,f"{fmt} {p['head'][:5]}"); return data

def export_report(c,rid,fmt):
    """Export using the stored verification snapshot and dataset version, not the currently active data."""
    r=c.execute("select * from reports where id=?",(rid,)).fetchone()
    if r is None: raise KeyError(rid)
    s=c.execute("select * from report_snapshots where report_id=? order by (stage='review') desc, rowid desc limit 1",(rid,)).fetchone()
    if s is None: raise ValueError("No verification snapshot recorded for this report")
    if sha256(r["body"].encode())!=s["body_sha256"]: raise ValueError("Report body changed since its verification snapshot")
    p=_build(r,[tuple(x) for x in json.loads(s["results_json"])],s["dataset_version"])
    data={"docx":to_docx,"pdf":to_pdf,"xlsx":to_xlsx}[fmt](p); audit(c,"EXPORT",rid,f"{fmt} {p['head'][:5]} {s['dataset_version']}"); return data
