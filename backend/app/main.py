from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from .db import Base, engine
from .config import settings
from .modules import auth, profile, resumes, quizzes, interviews, knowledge, coding, coach, models
@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    yield
app=FastAPI(title='Placement Studio API',version='1.0.0',lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=settings.cors_origins,allow_credentials=True,allow_methods=['GET','POST','PUT','DELETE'],allow_headers=['Content-Type','X-CSRF-Token'])
@app.middleware('http')
async def security_headers(request:Request,call_next):
    origin=request.headers.get('origin')
    if request.method not in ('GET','HEAD','OPTIONS'):
        if origin and origin not in settings.cors_origins: return JSONResponse({'detail':'Origin not allowed.'},status_code=403)
        try:
            if int(request.headers.get('content-length','0'))>3*1024*1024: return JSONResponse({'detail':'Request too large.'},status_code=413)
        except ValueError: return JSONResponse({'detail':'Invalid content length.'},status_code=400)
    response=await call_next(request)
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['X-Frame-Options']='DENY'
    response.headers['Referrer-Policy']='no-referrer'
    response.headers['Cache-Control']='no-store'
    return response
for router in (auth.router,profile.router,resumes.router,quizzes.router,interviews.router,knowledge.router,coding.router,coach.router,models.router): app.include_router(router,prefix='/api')
@app.get('/api/health')
def health(): return {'status':'ok','version':'1.0.0'}
