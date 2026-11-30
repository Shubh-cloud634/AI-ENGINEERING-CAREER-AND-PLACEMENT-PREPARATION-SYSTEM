import json
from fastapi import HTTPException
from sqlalchemy import select
from .db import Record

def save(db,user,kind,data):
    record=Record(user_id=user.id,kind=kind,data=json.dumps(data))
    db.add(record); db.commit(); db.refresh(record)
    return serialize(record)
def owned(db,user,record_id,kind):
    record=db.scalar(select(Record).where(Record.id==record_id,Record.user_id==user.id,Record.kind==kind))
    if not record: raise HTTPException(404,'Record not found.')
    return record
def history(db,user,kind=None):
    query=select(Record).where(Record.user_id==user.id)
    if kind: query=query.where(Record.kind==kind)
    return [serialize(r) for r in db.scalars(query.order_by(Record.id.desc()).limit(100))]

def serialize(record):
    data=json.loads(record.data)
    if record.kind=='interview':
        data['interview_type']=data.pop('kind', data.get('interview_type','Technical'))
    return {**data,'id':record.id,'kind':record.kind,'created':record.created}
