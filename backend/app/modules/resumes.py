import io, json, re, zipfile
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..db import get_db, User
from ..security import identity
from ..records import save, history
from ..taxonomy import extract
router=APIRouter(prefix='/resumes',tags=['Resume analysis'])
class Analysis(BaseModel):
    resume: str = Field(min_length=40,max_length=30000)
    job: str = Field(min_length=20,max_length=15000)
    title: str = Field(default='Resume review',max_length=100)
def analyze(resume, job):
    found, required = extract(resume), extract(job)
    matched=sorted(set(found)&set(required)); missing=sorted(set(required)-set(found))
    sections={key:bool(re.search(pattern,resume,re.I)) for key,pattern in {'education':r'education|university|college|degree|b\.?tech','projects':r'projects?','experience':r'experience|internship','contact':r'[^\s@]+@[^\s@]+\.[^\s@]+'}.items()}
    suggestions=[f'Add a clear {key} section.' for key,exists in sections.items() if not exists]
    if not re.search(r'\d+\s*(%|users|seconds|hours|customers)',resume,re.I): suggestions.append('Quantify a project outcome: time saved, users served, or measured improvement.')
    if missing: suggestions.append('Add evidence for missing skills only when you have used them; otherwise use the learning plan.')
    evidence={skill:next((line.strip()[:240] for line in resume.splitlines() if found[skill].lower() in line.lower()),found[skill]) for skill in matched}
    return {'method':'keyword-coverage-v1','score':round(100*len(matched)/len(required)) if required else None,'matched':matched,'missing':missing,'skills':sorted(found),'evidence':evidence,'sections':sections,'suggestions':suggestions,'roadmap':[{'skill':s,'action':f'Learn {s}, build one small project, then take a topic assessment.'} for s in missing], 'note':'Skill keyword coverage, not an ATS score or hiring prediction. Experience and proficiency require human review.'}
@router.post('/parse')
async def parse(file:UploadFile=File(...),user:User=Depends(identity)):
    raw=await file.read(2*1024*1024+1)
    if len(raw)>2*1024*1024: raise HTTPException(413,'Maximum file size is 2 MB.')
    name=(file.filename or '').lower()
    try:
        if name.endswith('.pdf'):
            from pypdf import PdfReader
            reader=PdfReader(io.BytesIO(raw))
            if len(reader.pages)>20: raise ValueError('Too many pages')
            text='\n'.join(page.extract_text() or '' for page in reader.pages)
        elif name.endswith('.docx'):
            from docx import Document
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                if sum(i.file_size for i in z.infolist())>10*1024*1024: raise ValueError('Expanded document too large')
            doc=Document(io.BytesIO(raw))
            seen_cells=set(); cell_texts=[]
            for t in doc.tables:
                for r in t.rows:
                    for c in r.cells:
                        cid=id(c._tc)
                        if cid not in seen_cells:
                            seen_cells.add(cid)
                            if c.text.strip(): cell_texts.append(c.text.strip())
            text='\n'.join([p.text.strip() for p in doc.paragraphs if p.text.strip()]+cell_texts)
        elif name.endswith('.txt'): text=raw.decode('utf-8')
        else: raise HTTPException(415,'Use PDF, DOCX, or UTF-8 TXT.')
    except HTTPException: raise
    except Exception: raise HTTPException(422,'Could not read this document. Try pasting the resume text.')
    # Clean duplicate consecutive lines & extra whitespace from PDF/DOCX extraction
    cleaned=[]; prev=None
    for line in text.splitlines():
        s=re.sub(r'[ \t]+',' ',line).strip()
        if not s: continue
        if s!=prev: cleaned.append(s)
        prev=s
    text='\n'.join(cleaned)
    if len(text.strip())<40: raise HTTPException(422,'No readable text. Scanned PDFs need OCR; paste the text instead.')
    if len(text)>30000: raise HTTPException(422,'Document text exceeds 30,000 characters.')
    return {'text':text}
@router.post('/analyze')
def review(body:Analysis,user:User=Depends(identity),db:Session=Depends(get_db)):
    return save(db,user,'resume',{'title':body.title,'resume':body.resume,'job':body.job,**analyze(body.resume,body.job)})
@router.get('')
def reviews(user:User=Depends(identity),db:Session=Depends(get_db)): return history(db,user,'resume')
