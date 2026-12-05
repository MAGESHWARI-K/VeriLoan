"""SQLite-backed workflow checkpoint store."""
import json
from sqlalchemy import select, update
from utils.database import engine, workflow_runs, init_database
def checkpoint(run_id, app_id, status, state):
    init_database(); payload=json.dumps(state,default=str)
    with engine.begin() as c:
        found=c.execute(select(workflow_runs.c.run_id).where(workflow_runs.c.run_id==run_id)).first()
        vals={'app_id':app_id,'status':status,'state_json':payload}
        if found: c.execute(update(workflow_runs).where(workflow_runs.c.run_id==run_id).values(**vals))
        else: c.execute(workflow_runs.insert().values(run_id=run_id,**vals))
def load_run(run_id):
    init_database()
    with engine.connect() as c: r=c.execute(select(workflow_runs).where(workflow_runs.c.run_id==run_id)).first()
    if not r:return None
    d=dict(r._mapping); d['state']=json.loads(d.pop('state_json')); return d
def recent_runs(limit=20):
    init_database()
    with engine.connect() as c: rows=c.execute(select(workflow_runs.c.run_id,workflow_runs.c.app_id,workflow_runs.c.status,workflow_runs.c.updated_at).order_by(workflow_runs.c.updated_at.desc()).limit(limit)).fetchall()
    return [dict(r._mapping) for r in rows]
