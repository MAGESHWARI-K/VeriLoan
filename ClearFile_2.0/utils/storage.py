import json
from sqlalchemy import select, update
from utils.database import engine, applications, init_database
def _dump(v): return json.dumps(v, ensure_ascii=False, default=str)
def _decode(row):
    if row is None: return None
    d=dict(row._mapping)
    for k in ('documents','extracted','findings','anomalies'):
        try: d[k]=json.loads(d.get(k) or '{}')
        except Exception: d[k]={}
    return d
def init_db(): init_database()
def save_application(application_id, documents, extracted, findings, anomalies, memo):
    init_database()
    values={'application_id':application_id,'documents':_dump(documents),'extracted':_dump(extracted),'findings':_dump(findings),'anomalies':_dump(anomalies),'memo':memo}
    with engine.begin() as c:
        exists=c.execute(select(applications.c.application_id).where(applications.c.application_id==application_id)).first()
        if exists: c.execute(update(applications).where(applications.c.application_id==application_id).values(**values))
        else: c.execute(applications.insert().values(**values))
def get_all_applications():
    init_database()
    with engine.connect() as c: rows=c.execute(select(applications).order_by(applications.c.updated_at.desc())).fetchall()
    return [_decode(r) for r in rows]
def get_application(app_id):
    init_database()
    with engine.connect() as c: row=c.execute(select(applications).where(applications.c.application_id==app_id)).first()
    return _decode(row)
def save_review(app_id,status,notes):
    init_database()
    with engine.begin() as c: c.execute(update(applications).where(applications.c.application_id==app_id).values(review_status=status,review_notes=notes))
