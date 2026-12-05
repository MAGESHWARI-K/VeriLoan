"""SQLite-backed background workflow queue."""
import json, uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy import select, update, and_
from utils.database import engine, workflow_jobs, init_database
STALE_AFTER_MINUTES=15; MAX_JOB_ATTEMPTS=2
def _row(r):
    if not r:return None
    d=dict(r._mapping); d['result']=json.loads(d.pop('result_json')) if d.get('result_json') else None; return d
def init_jobs(): init_database()
def enqueue_job(application_id):
    if not application_id or not str(application_id).strip(): raise ValueError('application_id is required')
    init_jobs(); jid=str(uuid.uuid4())
    with engine.begin() as c: c.execute(workflow_jobs.insert().values(job_id=jid,application_id=str(application_id),status='queued',attempts=0))
    return get_job(jid)
def get_job(job_id):
    init_jobs()
    with engine.connect() as c:r=c.execute(select(workflow_jobs).where(workflow_jobs.c.job_id==job_id)).first()
    return _row(r)
def list_jobs(limit=25):
    init_jobs()
    with engine.connect() as c:rows=c.execute(select(workflow_jobs).order_by(workflow_jobs.c.created_at.desc()).limit(int(limit))).fetchall()
    return [_row(r) for r in rows]
def claim_next_job(worker_id):
    init_jobs()
    # Conditional update prevents two workers from claiming the same queued job.
    with engine.begin() as c:
        stale=datetime.now(timezone.utc)-timedelta(minutes=STALE_AFTER_MINUTES)
        c.execute(update(workflow_jobs).where(and_(workflow_jobs.c.status=='running',workflow_jobs.c.updated_at<stale)).values(status='queued',worker_id=None,error_message='Recovered stale worker lease'))
        candidate=c.execute(select(workflow_jobs.c.job_id).where(workflow_jobs.c.status=='queued').order_by(workflow_jobs.c.created_at).limit(1)).first()
        if not candidate:return None
        jid=candidate[0]
        result=c.execute(update(workflow_jobs).where(and_(workflow_jobs.c.job_id==jid,workflow_jobs.c.status=='queued')).values(status='running',attempts=workflow_jobs.c.attempts+1,worker_id=worker_id))
        if result.rowcount != 1:return None
        row=c.execute(select(workflow_jobs).where(workflow_jobs.c.job_id==jid)).first()
        return _row(row)
def finish_job(job_id,result):
    with engine.begin() as c:c.execute(update(workflow_jobs).where(workflow_jobs.c.job_id==job_id).values(status='completed',result_json=json.dumps(result,ensure_ascii=False,default=str),error_message=None))
def fail_job(job_id,message,retry=False):
    with engine.begin() as c:
        r=c.execute(select(workflow_jobs.c.attempts).where(workflow_jobs.c.job_id==job_id)).first()
        if not r:return
        status='queued' if retry and r[0]<MAX_JOB_ATTEMPTS else 'failed'
        c.execute(update(workflow_jobs).where(workflow_jobs.c.job_id==job_id).values(status=status,error_message=str(message)[:300],worker_id=None))
