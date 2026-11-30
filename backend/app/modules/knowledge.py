from pathlib import Path
import re
from fastapi import APIRouter, Depends, Query
from ..security import identity
router=APIRouter(prefix='/knowledge',tags=['Learning library'])
ROOT=Path(__file__).resolve().parents[3]/'data'/'knowledge'
@router.get('')
def search(q:str=Query(default='',max_length=120),user=Depends(identity)):
    terms=set(re.findall(r'\w+',q.lower()))
    docs=[]
    for path in sorted(ROOT.glob('*.md')):
        text=path.read_text(encoding='utf-8-sig')
        score=sum(text.lower().count(t) for t in terms)
        if not terms or score: docs.append({'id':path.stem,'title':text.splitlines()[0].lstrip('# '),'content':text,'score':score})
    return sorted(docs,key=lambda x:x['score'],reverse=True)[:10]
