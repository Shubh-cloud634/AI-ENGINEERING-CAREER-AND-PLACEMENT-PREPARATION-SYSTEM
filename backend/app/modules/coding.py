import json, shutil, subprocess, tempfile, time, random, threading
from sqlalchemy import select, update
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..db import User, Record, get_db
from ..security import identity, limit
from ..records import save, owned, serialize
router=APIRouter(prefix='/coding',tags=['Coding practice'])
PROBLEMS=[{'id':'two-sum','title':'Two sum','difficulty':'Easy','description':'Return indices of two distinct elements whose sum equals target. Exactly one answer exists. Return the smaller index first.','signature':'def solve(nums, target):\n    # Return [first_index, second_index]\n    pass','examples':[{'input':'[2, 7, 11, 15], 9','output':'[0, 1]'}]}, {'id':'balanced','title':'Balanced brackets','difficulty':'Easy','description':'Return True if a string of (), [] and {} brackets is balanced. The empty string is balanced.','signature':'def solve(text):\n    pass','examples':[{'input':'"([])"','output':'True'}]}]
TESTS={'two-sum':[([[2,7,11,15],9],[0,1]),([[3,2,4],6],[1,2]),([[3,3],6],[0,1]),([[-1,0,1],0],[0,2])], 'balanced':[(['([])'],True),(['([)]'],False),([''],True),(['{[()]}'],True),(['('],False)]}
from ..coding_bank import PROBLEMS as BANK, TESTS as BANK_TESTS
for problem in PROBLEMS:
    problem.update(topic='Hashing' if problem['id']=='two-sum' else 'Stacks', family=problem['id'], time_limit_seconds=15*60)
PROBLEMS += BANK
TESTS.update(BANK_TESTS)
BY_ID = {p['id']:p for p in PROBLEMS}

START_LOCK=threading.Lock()

class StartAttempt(BaseModel):
    topic:str=Field(min_length=1,max_length=60)

@router.get('/attempt/active')
def active_attempt(user:User=Depends(identity),db:Session=Depends(get_db)):
    records=db.scalars(select(Record).where(Record.user_id==user.id,Record.kind=='coding_attempt').order_by(Record.id.desc()).limit(50))
    for record in records:
        data=json.loads(record.data)
        if data['status']=='active' and data['deadline']>time.time():
            return {**serialize(record),'problem':BY_ID[data['problem_id']],'server_now':time.time()}
    return None

@router.post('/start')
def start_attempt(body:StartAttempt,request:Request,user:User=Depends(identity),db:Session=Depends(get_db)):
    with START_LOCK:
        return _start_attempt(body,request,user,db)

def _start_attempt(body,request,user,db):
    limit(request,'coding-start',30)
    choices=[p for p in PROBLEMS if p['topic']==body.topic]
    if not choices: raise HTTPException(422,'Unknown coding topic.')
    existing=active_attempt(user,db)
    if existing: return existing
    recent=db.scalars(select(Record).where(Record.user_id==user.id,Record.kind=='coding_attempt').order_by(Record.id.desc()).limit(100))
    seen={json.loads(r.data)['problem_id'] for r in recent}
    problem=random.SystemRandom().choice([p for p in choices if p['id'] not in seen] or choices)
    now=time.time()
    result=save(db,user,'coding_attempt',{'problem_id':problem['id'],'topic':problem['topic'],'started_at':now,'deadline':now+problem['time_limit_seconds'],'status':'active','run_token':None})
    return {**result,'problem':problem,'server_now':time.time()}

@router.post('/attempt/{attempt_id}/end')
def end_attempt(attempt_id:int,user:User=Depends(identity),db:Session=Depends(get_db)):
    record=owned(db,user,attempt_id,'coding_attempt');data=json.loads(record.data)
    data['status']='ended';record.data=json.dumps(data);db.commit()
    return {'status':'ended'}

@router.get('')
def problems(user=Depends(identity)): return PROBLEMS
class Submission(BaseModel):
    problem_id:str
    attempt_id:int
    code:str=Field(min_length=10,max_length=12000)
@router.post('/submit')
def submit(body:Submission,request:Request,user:User=Depends(identity),db:Session=Depends(get_db)):
    limit(request,'coding',10)
    if body.problem_id not in TESTS: raise HTTPException(422,'Unknown problem.')
    attempt=owned(db,user,body.attempt_id,'coding_attempt'); original=attempt.data; attempt_data=json.loads(original)
    if attempt_data['problem_id']!=body.problem_id: raise HTTPException(422,'Problem does not match this attempt.')
    if attempt_data['status']!='active' or time.time()>attempt_data['deadline']: raise HTTPException(409,'This timed attempt has ended. Start a new challenge.')
    if attempt_data.get('run_token') and time.time()-attempt_data.get('run_started',0)<300: raise HTTPException(409,'Tests are already running for this attempt.')
    if not shutil.which('docker'): raise HTTPException(503,'Docker is required for isolated code execution. See docs/SETUP.md.')
    image='placement-runner:local'
    try:
        check=subprocess.run(['docker','image','inspect',image],capture_output=True,timeout=8)
        if check.returncode:
            if b'No such image' in check.stderr: raise HTTPException(503,'Build the local coding runner first: docker build -t placement-runner:local infra/runner')
            raise HTTPException(503,'Docker engine is unavailable. Start Docker Desktop and wait for its engine to be ready.')
    except (OSError,subprocess.TimeoutExpired): raise HTTPException(503,'Docker is unavailable.')
    import uuid
    token=uuid.uuid4().hex
    attempt_data.update(run_token=token,run_started=time.time())
    claim=db.execute(update(Record).where(Record.id==attempt.id,Record.data==original).values(data=json.dumps(attempt_data)))
    if claim.rowcount!=1: db.rollback();raise HTTPException(409,'This attempt changed. Reload before running tests.')
    db.commit()
    container='placement-'+token
    # Code never executes in the API process. Fixed tests are evaluated outside the candidate process.
    runner='import json,sys\nfrom solution import solve\na=json.loads(sys.stdin.read())\nprint(json.dumps(solve(*a)))\n'
    results=[]
    with tempfile.TemporaryDirectory(prefix='placement-code-') as directory:
        root=Path(directory); (root/'solution.py').write_text(body.code,encoding='utf-8');(root/'runner.py').write_text(runner,encoding='utf-8')
        for args,expected in TESTS[body.problem_id]:
            try:
                proc=subprocess.run(['docker','run','--rm','--name',container,'--network','none','--memory','96m','--cpus','0.5','--pids-limit','32','--read-only','--cap-drop','ALL','--security-opt','no-new-privileges','--user','65534:65534','--env','PYTHONDONTWRITEBYTECODE=1','-v',str(root)+':/work:ro','-w','/work','-i',image,'sh','-c','set -o pipefail; python runner.py 2>&1 | head -c 65536'],input=json.dumps(args),capture_output=True,text=True,timeout=8)
                # The fixed pipe caps combined stdout/stderr before it reaches the API.
                value=json.loads(proc.stdout) if len(proc.stdout)<65536 and proc.returncode==0 else None
                results.append(value==expected and type(value)==type(expected))
            except (subprocess.TimeoutExpired,ValueError,OSError): results.append(False)
            finally:
                try: subprocess.run(['docker','rm','-f',container],capture_output=True,timeout=5)
                except (OSError,subprocess.TimeoutExpired): pass
    db.refresh(attempt)
    current=json.loads(attempt.data)
    if current.get('run_token')==token:
        current['run_token']=None;attempt.data=json.dumps(current);db.commit()
    return save(db,user,'coding',{'title':body.problem_id,'attempt_id':body.attempt_id,'submitted_before_deadline':True,'passed':sum(results),'total':len(results),'score':round(100*sum(results)/len(results))})


