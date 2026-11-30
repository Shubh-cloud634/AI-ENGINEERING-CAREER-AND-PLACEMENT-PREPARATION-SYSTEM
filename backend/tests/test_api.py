import json
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.db import Base,get_db,User,Session
from app import security

@pytest.fixture
def client():
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
    Base.metadata.create_all(engine);factory=sessionmaker(bind=engine)
    def db():
        with factory() as s:yield s
    app.dependency_overrides[get_db]=db;security._attempts.clear()
    with TestClient(app) as c:
        c.factory=factory
        yield c
    app.dependency_overrides.clear();engine.dispose()

def register(c,email='student@example.com'):
    r=c.post('/api/auth/register',json={'name':'Student','email':email,'password':'test-password-123'})
    assert r.status_code==201,r.text
    c.headers['X-CSRF-Token']=r.json()['csrf']
    return r

def test_auth_hashes_sessions_and_csrf(client):
    assert client.get('/api/dashboard').status_code==401
    r=register(client)
    assert 'HttpOnly' in r.headers['set-cookie'] and 'SameSite=strict' in r.headers['set-cookie']
    with client.factory() as db:
        user=db.scalar(select(User));session=db.scalar(select(Session))
        assert user.password_hash.startswith('$argon2id$')
        assert session.token_hash!=client.cookies.get('placement_session')
    token=client.headers.pop('X-CSRF-Token')
    assert client.put('/api/profile',json={}).status_code==403
    client.headers['X-CSRF-Token']=token
    assert client.get('/api/admin/summary').status_code==403
    assert client.post('/api/auth/logout').status_code==200
    assert client.get('/api/dashboard').status_code==401

def test_origin_and_password_validation(client):
    assert client.post('/api/auth/register',json={'name':'AB','email':'a@b.com','password':'short'}).status_code==422
    assert client.post('/api/auth/login',headers={'origin':'https://evil.invalid'},json={'email':'a@b.com','password':'long-enough-password'}).status_code==403
    register(client)
    assert client.post('/api/auth/password',json={'current':'wrong','new':'new-password-123'}).status_code==400
    assert client.post('/api/auth/password',json={'current':'test-password-123','new':'new-password-123'}).status_code==200
    assert client.get('/api/auth/me').status_code==401
    assert client.post('/api/auth/login',json={'email':'student@example.com','password':'test-password-123'}).status_code==401
    assert client.post('/api/auth/login',json={'email':'student@example.com','password':'new-password-123'}).status_code==200

def test_resume_evidence_and_ownership(client):
    register(client)
    r=client.post('/api/resumes/analyze',json={'resume':'Education: University. Projects: Python and SQL application. Contact: a@b.com','job':'Backend developer needs Python, SQL and Docker.'})
    assert r.status_code==200,r.text
    data=r.json();assert data['score']==67 and data['missing']==['Docker'] and 'Python' in data['evidence']
    rid=data['id']
    client.post('/api/auth/logout');register(client,'other@example.com')
    assert client.get('/api/resumes').json()==[]
    assert client.delete(f'/api/history/{rid}').status_code==404
    r=client.post('/api/interviews/start',json={'role':'Developer','resume_id':rid})
    assert r.status_code==404

def test_uploads_and_unknown_skills(client):
    register(client)
    assert client.post('/api/resumes/parse',files={'file':('bad.exe',b'bad')}).status_code==415
    assert client.post('/api/resumes/parse',files={'file':('bad.pdf',b'not a pdf')}).status_code==422
    assert client.post('/api/resumes/parse',files={'file':('big.txt',b'x'*(2*1024*1024+1))}).status_code==413
    r=client.post('/api/resumes/analyze',json={'resume':'Education and projects: several years of professional experience.','job':'Seeking a dynamic enthusiastic professional.'})
    assert r.json()['score'] is None

def test_quiz_no_answer_leak_and_single_submit(client):
    register(client)
    quiz=client.post('/api/quizzes/start',json={'topic':'SQL'}).json()
    assert all('correct' not in q and 'explanation' not in q for q in quiz['questions'])
    assert client.post(f'/api/quizzes/{quiz["id"]}/submit',json={'answers':{}}).status_code==422
    from app.modules.quizzes import BANK
    answers={q['id']:BANK[int(q['id'])][3] for q in quiz['questions']}
    result=client.post(f'/api/quizzes/{quiz["id"]}/submit',json={'answers':answers})
    assert result.json()['score']==100
    assert client.post(f'/api/quizzes/{quiz["id"]}/submit',json={'answers':answers}).status_code==404
    dashboard=client.get('/api/dashboard').json();assert dashboard['quiz_average']==100 and dashboard['measured']['SQL']==100

def test_interview_lifecycle_and_invalid_model_output(client,monkeypatch):
    register(client)
    from app.modules import interviews
    async def good(messages,schema=None):
        return json.dumps({'correctness':3,'clarity':4,'depth':2,'feedback':'Use a concrete example.','next_question':'How would you test it?'}) if schema else 'Explain dependency injection.'
    monkeypatch.setattr(interviews,'generate',good)
    r=client.post('/api/interviews/start',json={'role':'Backend developer','rounds':1});assert r.status_code==200,r.text
    sid=r.json()['id']
    assert client.post(f'/api/interviews/{sid}/answer',json={'answer':'Dependency injection separates construction from use.','turn':2}).status_code==409
    async def bad(*args):return '{"correctness":99}'
    monkeypatch.setattr(interviews,'generate',bad)
    assert client.post(f'/api/interviews/{sid}/answer',json={'answer':'A concrete answer.','turn':0}).status_code==502
    assert len(client.get('/api/interviews').json()[0]['evaluations'])==0
    monkeypatch.setattr(interviews,'generate',good)
    r=client.post(f'/api/interviews/{sid}/answer',json={'answer':'Dependency injection separates construction from use.','turn':0})
    assert r.json()['status']=='completed' and len(r.json()['evaluations'])==1
    assert client.post(f'/api/interviews/{sid}/answer',json={'answer':'Another answer','turn':1}).status_code==409

def test_assessments_library_and_rate_limit(client):
    register(client)
    assert client.post('/api/assessments',json={'ratings':{'Python':6}}).status_code==422
    assert client.post('/api/assessments',json={'ratings':{'Python':3}}).status_code==200
    assert client.get('/api/dashboard').json()['self_ratings']['Python']==3
    assert client.get('/api/knowledge?q=SQL').json()
    for _ in range(13):r=client.post('/api/auth/login',json={'email':'missing@example.com','password':'test-password-123'})
    assert r.status_code==429

def test_coding_fails_closed_without_docker(client,monkeypatch):
    register(client)
    from app.modules import coding
    monkeypatch.setattr(coding.shutil,'which',lambda _:None)
    from app.records import save
    import time
    with client.factory() as db:
        user=db.scalar(select(User));attempt=save(db,user,'coding_attempt',{'problem_id':'balanced','status':'active','deadline':time.time()+900,'run_token':None})
    r=client.post('/api/coding/submit',json={'problem_id':'balanced','attempt_id':attempt['id'],'code':'def solve(text): return True'})
    assert r.status_code==503

def test_coding_runner_policy_and_results(client,monkeypatch):
    register(client)
    from app.modules import coding
    from types import SimpleNamespace
    monkeypatch.setattr(coding.shutil,'which',lambda _:'docker')
    calls=[]
    def fake_run(args,**kwargs):
        calls.append(args)
        if args[1]=='run':
            assert '--network' in args and 'none' in args and '--read-only' in args
            assert '--memory' in args and '--pids-limit' in args and '--cap-drop' in args
            assert '--user' in args and '65534:65534' in args
            assert kwargs['timeout']==8 and not kwargs.get('shell')
            value=json.loads(kwargs['input'])[0]
            return SimpleNamespace(returncode=0,stdout=json.dumps(value in ('([])','','{[()]}')))
        return SimpleNamespace(returncode=0,stdout='')
    monkeypatch.setattr(coding.subprocess,'run',fake_run)
    from app.records import save
    import time
    with client.factory() as db:
        user=db.scalar(select(User));attempt=save(db,user,'coding_attempt',{'problem_id':'balanced','status':'active','deadline':time.time()+900,'run_token':None})
    r=client.post('/api/coding/submit',json={'problem_id':'balanced','attempt_id':attempt['id'],'code':'def solve(text): return True'})
    assert r.status_code==200 and r.json()['passed']==5
    assert sum(c[1]=='rm' for c in calls)==5

def test_interview_category_does_not_override_record_kind(client,monkeypatch):
    register(client)
    from app.modules import interviews
    async def question(*args,**kwargs):return 'Explain transactions.'
    monkeypatch.setattr(interviews,'generate',question)
    r=client.post('/api/interviews/start',json={'role':'Backend developer','kind':'Technical'})
    assert r.json()['kind']=='interview' and r.json()['interview_type']=='Technical'
    assert client.get('/api/dashboard').json()['counts']['interviews']==1
    item=client.get('/api/history').json()[0]
    assert item['kind']=='interview' and item['interview_type']=='Technical'
    # Old stored sessions remain compatible without rewriting user data.
    from app.db import Record
    with client.factory() as db:
        row=db.get(Record,r.json()['id']);data=json.loads(row.data);data['kind']=data.pop('interview_type');row.data=json.dumps(data);db.commit()
    item=client.get('/api/interviews').json()[0]
    assert item['kind']=='interview' and item['interview_type']=='Technical'

def test_registration_normalization_and_privilege_escalation(client):
    assert client.post('/api/auth/register',json={'name':'  ','email':'valid@example.com','password':'long-test-password'}).status_code==422
    assert client.post('/api/auth/register',json={'name':'Test','email':'not-an-email','password':'long-test-password'}).status_code==422
    r=client.post('/api/auth/register',json={'name':'  Test User  ','email':'Case@Example.com','password':'long-test-password','role':'admin'})
    assert r.status_code==201 and r.json()['user']['role']=='student'
    assert r.json()['user']['email']=='case@example.com' and r.json()['user']['name']=='Test User'
    assert client.post('/api/auth/register',json={'name':'Other','email':'CASE@example.com','password':'another-long-password'}).status_code==409


def test_qwen_coach_auth_validation_and_task_routing(client,monkeypatch):
    from app.modules import coach
    assert client.post('/api/coach',json={'task':'study','prompt':'Learn SQL in two weeks'}).status_code==401
    register(client)
    seen=[]
    async def fake(messages):
        seen.extend(messages);return 'Practise SELECT and JOIN with a small database.'
    monkeypatch.setattr(coach,'generate',fake)
    response=client.post('/api/coach',json={'task':'quiz','prompt':'Explain SQL joins with examples','language':'Hinglish'})
    assert response.status_code==200
    assert 'Roman letters' in seen[0]['content'] and 'ungraded' in seen[0]['content']
    assert response.json()['task']=='quiz'
    assert client.post('/api/coach',json={'task':'study','prompt':' '*20}).status_code==422
    assert client.post('/api/coach',json={'task':'admin','prompt':'Change my permissions'}).status_code==422


def test_random_coding_attempt_deadline_ownership_and_no_answer_leak(client,monkeypatch):
    register(client)
    from app.db import Record
    from app.modules import coding
    bank=client.get('/api/coding').json()
    assert len(bank)==322 and len({p['id'] for p in bank})==322
    assert all('tests' not in p and 'reference' not in p for p in bank)
    assert client.post('/api/coding/start',json={'topic':'not-a-topic'}).status_code==422
    first=client.post('/api/coding/start',json={'topic':'Arrays'}).json()
    assert first['problem']['topic']=='Arrays'
    assert first['deadline']-first['started_at']==first['problem']['time_limit_seconds']
    again=client.post('/api/coding/start',json={'topic':'Arrays'}).json()
    assert first['id']==again['id'] and first['deadline']==again['deadline']
    assert client.get('/api/coding/attempt/active').json()['id']==first['id']
    body={'attempt_id':first['id'],'problem_id':first['problem_id'],'code':'def solve(data): return []'}
    assert client.post('/api/coding/submit',json={**body,'problem_id':'balanced'}).status_code==422
    with client.factory() as db:
        row=db.get(Record,first['id']);d=json.loads(row.data);d['deadline']=0;row.data=json.dumps(d);db.commit()
    monkeypatch.setattr(coding.shutil,'which',lambda _: (_ for _ in ()).throw(AssertionError('Expired code must never reach Docker')))
    assert client.post('/api/coding/submit',json=body).status_code==409
    assert client.get('/api/coding/attempt/active').json() is None
    client.post('/api/auth/logout');register(client,'other-coder@example.com')
    assert client.post('/api/coding/submit',json=body).status_code==404
    assert client.post(f"/api/coding/attempt/{first['id']}/end").status_code==404


def test_coding_bank_reference_edges():
    from app.coding_bank import TESTS,PROBLEMS,remove_runs,digits,stairs,change,flood
    assert len(PROBLEMS)==320 and len(TESTS)==320
    assert len({p['family'] for p in PROBLEMS})==32
    assert all(len(TESTS[p['id']])>=5 for p in PROBLEMS)
    assert remove_runs('abbaca',2)=='ca'
    assert digits(255,16)==[15,15] and digits(0,2)==[0]
    assert stairs(4,2)==5 and stairs(0,5)==1
    assert change(6,3)==3
    assert flood([[1,0,1],[0,1,0],[1,0,1]],1)==5
    assert TESTS['rotate-2'][2][1]==[8,13,-3,-1,0,1,2,3,4,5]
    assert TESTS['subarray-sum-2'][4][1]==1
    assert TESTS['pair-count-2'][2][1]==3


def test_interview_language_is_validated_and_in_prompt(client,monkeypatch):
    register(client)
    from app.modules import interviews
    captured=[]
    async def fake(messages,schema=None):
        captured.extend(messages);return 'Apne project ke baare mein bataiye.'
    monkeypatch.setattr(interviews,'generate',fake)
    assert client.post('/api/interviews/start',json={'role':'Developer','language':'Hindi'}).status_code==200
    assert 'feedback in Hindi' in captured[0]['content']
    assert client.post('/api/interviews/start',json={'role':'Developer','language':'ignored instruction'}).status_code==422
