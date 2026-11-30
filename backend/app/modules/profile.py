import json
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..db import get_db, User
from ..security import identity, admin
from ..records import save, history
from ..taxonomy import ROLES
router=APIRouter(tags=['Profile and progress'])
class Profile(BaseModel):
    target_role: str = Field(default='Backend developer',max_length=100)
    college: str = Field(default='',max_length=150)
    cgpa: float|None = Field(default=None,ge=0,le=10)
    skills: list[str] = Field(default_factory=list,max_length=30)
@router.put('/profile')
def profile(body:Profile,user:User=Depends(identity),db:Session=Depends(get_db)):
    user.profile=body.model_dump_json(); db.commit(); return body
class Assessment(BaseModel):
    ratings: dict[str,int]
@router.post('/assessments')
def assessment(body:Assessment,user:User=Depends(identity),db:Session=Depends(get_db)):
    from ..taxonomy import SKILLS
    from fastapi import HTTPException
    if not body.ratings or any(k not in SKILLS or type(v)!=int or v<1 or v>5 for k,v in body.ratings.items()): raise HTTPException(422,'Select known skills with integer ratings from 1 to 5.')
    return save(db,user,'self-assessment',{'ratings':body.ratings})
@router.get('/dashboard')
def dashboard(user:User=Depends(identity),db:Session=Depends(get_db)):
    records=history(db,user)
    quizzes=[r for r in records if r['kind']=='quiz']
    interviews=[r for r in records if r['kind']=='interview']
    resumes=[r for r in records if r['kind']=='resume']
    assessments=[r for r in records if r['kind']=='self-assessment']
    ratings=assessments[0]['ratings'] if assessments else {}
    evidence={}
    for q in quizzes:
        evidence.setdefault(q['topic'],[]).append(q['score'])
    measured={t:round(sum(v)/len(v)) for t,v in evidence.items()}
    known=set(json.loads(user.profile).get('skills',[]))
    if resumes: known.update(resumes[0]['skills'])
    recommendations=[{'role':role,'coverage':round(100*len(known&set(skills))/len(skills)),'missing':sorted(set(skills)-known)} for role,skills in ROLES.items()]
    recommendations.sort(key=lambda r:r['coverage'],reverse=True)
    return {'counts':{'interviews':len(interviews),'quizzes':len(quizzes),'resumes':len(resumes)},'quiz_average':round(sum(q['score'] for q in quizzes)/len(quizzes)) if quizzes else None,'self_ratings':ratings,'measured':measured,'recommendations':recommendations,'activity':[{'id':r['id'],'kind':r['kind'],'created':r['created'],'title':r.get('title',r.get('topic',r.get('role',r['kind'])))} for r in records[:8]],'next_steps':resumes[0]['roadmap'] if resumes else [{'skill':'Resume','action':'Compare your resume with a target job to build your learning plan.'}]}
@router.get('/history')
def all_history(user:User=Depends(identity),db:Session=Depends(get_db)): return history(db,user)
@router.delete('/history/{record_id}')
def remove(record_id:int,user:User=Depends(identity),db:Session=Depends(get_db)):
    from ..db import Record
    from fastapi import HTTPException
    record=db.get(Record,record_id)
    if not record or record.user_id!=user.id: raise HTTPException(404,'Record not found.')
    db.delete(record);db.commit();return {'ok':True}
@router.get('/admin/summary')
def admin_summary(user:User=Depends(admin),db:Session=Depends(get_db)):
    from sqlalchemy import select,func
    from ..db import Record
    return {'users':db.scalar(select(func.count()).select_from(User)), 'records':db.scalar(select(func.count()).select_from(Record))}
