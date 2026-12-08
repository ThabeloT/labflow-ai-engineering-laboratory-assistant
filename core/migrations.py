"""Additive, recorded schema migrations. Existing tables are never altered or dropped."""
import datetime as dt
M=[(1,"baseline tables: audit, reports, imports (created by workflow.conn)",""),
(2,"local persistence extension: dataset versions, uploaded files, report snapshots","""
create table if not exists dataset_versions(version_id text primary key, created text, reason text, run_id text, parent_version text);
create table if not exists dataset_tables(version_id text, table_name text, rows_json text, row_count integer, sha256 text, primary key(version_id,table_name));
create table if not exists app_state(key text primary key, value text);
create table if not exists uploaded_files(run_id text primary key, filename text, ftype text, size integer, sha256 text, stored_path text, ts text);
create table if not exists report_snapshots(snapshot_id text primary key, report_id text, stage text, dataset_version text, body_sha256 text, results_json text, created text)""")]
def migrate(c):
    c.execute("create table if not exists schema_migrations(version integer primary key, name text, applied text)")
    done={r[0] for r in c.execute("select version from schema_migrations")}
    for v,n,sql in M:
        if v in done: continue
        for s in filter(None,(x.strip() for x in sql.split(";"))): c.execute(s)
        c.execute("insert into schema_migrations values(?,?,?)",(v,n,dt.datetime.now().isoformat(timespec="seconds")))
    c.commit()
