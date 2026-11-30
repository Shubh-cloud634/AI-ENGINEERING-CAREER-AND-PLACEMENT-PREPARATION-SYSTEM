"""Manual local integration smoke; creates a clearly labelled QA account."""
import json,secrets,time
from pathlib import Path
import httpx
base='http://127.0.0.1:8000/api'
with httpx.Client(base_url=base,timeout=240) as client:
    email='qa-local@placement.test';password='Local-QA-Only-2026!'
    r=client.post('/auth/register',json={'name':'Local QA','email':email,'password':password})
    if r.status_code==409:r=client.post('/auth/login',json={'email':email,'password':password})
    r.raise_for_status();client.headers['X-CSRF-Token']=r.json()['csrf']
    status=client.get('/interviews/status');status.raise_for_status();print('Ollama status:',status.json(),flush=True)
    begin=time.monotonic();r=client.post('/interviews/start',json={'role':'Python backend developer','kind':'Technical','rounds':1});print('Interview start:',r.status_code,'seconds',round(time.monotonic()-begin,1),flush=True)
    if r.status_code==200:
        data=r.json();print('Question:',data['messages'][0]['content'],flush=True)
        r=client.post(f'/interviews/{data["id"]}/answer',json={'answer':'I use dependency injection to pass a database session into a handler, so the handler does not construct it. This separates responsibilities and lets tests provide a fake session. FastAPI Depends can manage cleanup using yield.','turn':0})
        print('Answer evaluation:',r.status_code,flush=True)
        if r.status_code==200:print('Status:',r.json()['status'],'Feedback:',r.json()['evaluations'][0],flush=True)
        else:print(r.text,flush=True)
    else:print(r.text,flush=True)
