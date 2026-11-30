import json, re, secrets, time
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session as DB
from ..db import get_db, User, Session
from ..security import identity, digest, hasher, password_ok, DUMMY_HASH, limit
from ..config import settings
router = APIRouter(prefix='/auth', tags=['Authentication'])
class Credentials(BaseModel):
    email: str = Field(max_length=254)
    password: str = Field(min_length=10, max_length=128)
    @field_validator('email')
    @classmethod
    def valid_email(cls, v):
        v = v.strip().lower()
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', v): raise ValueError('Enter a valid email address')
        return v
class Registration(Credentials):
    name: str = Field(min_length=2, max_length=80)
    @field_validator('name')
    @classmethod
    def valid_name(cls, value):
        value=value.strip()
        if len(value)<2: raise ValueError('Enter a name with at least two non-whitespace characters')
        return value
def public(user): return {'id':user.id,'name':user.name,'email':user.email,'role':user.role,'profile':json.loads(user.profile)}
def establish(user, response, request, db):
    old = request.cookies.get('placement_session')
    if old: db.execute(delete(Session).where(Session.token_hash == digest(old)))
    db.execute(delete(Session).where(Session.expires < int(time.time())))
    token, csrf = secrets.token_urlsafe(48), secrets.token_urlsafe(32)
    db.add(Session(token_hash=digest(token), user_id=user.id, csrf=csrf, expires=int(time.time())+86400))
    db.commit()
    response.set_cookie('placement_session',token,httponly=True,secure=settings.cookie_secure,samesite=settings.cookie_samesite,max_age=86400,path='/')
    return {'user':public(user),'csrf':csrf}
@router.post('/register', status_code=201)
def register(body: Registration, response: Response, request: Request, db: DB=Depends(get_db)):
    limit(request)
    user = User(email=body.email, name=body.name.strip(),password_hash=hasher.hash(body.password))
    db.add(user)
    try: db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409,'An account with this email already exists.')
    return establish(user,response,request,db)
@router.post('/login')
def login(body: Credentials, response: Response, request: Request, db: DB=Depends(get_db)):
    limit(request)
    user = db.scalar(select(User).where(User.email==body.email))
    valid = password_ok(user.password_hash if user else DUMMY_HASH,body.password)
    if not user or not valid: raise HTTPException(401,'Incorrect email or password.')
    if hasher.check_needs_rehash(user.password_hash): user.password_hash=hasher.hash(body.password)
    return establish(user,response,request,db)
@router.get('/me')
def me(request:Request,user:User=Depends(identity),db:DB=Depends(get_db)):
    session=db.get(Session,digest(request.cookies['placement_session']))
    return {'user':public(user),'csrf':session.csrf}
@router.post('/logout')
def logout(request:Request,response:Response,user:User=Depends(identity),db:DB=Depends(get_db)):
    db.execute(delete(Session).where(Session.token_hash==digest(request.cookies['placement_session'])))
    db.commit()
    response.delete_cookie('placement_session',path='/',secure=settings.cookie_secure,samesite=settings.cookie_samesite)
    return {'ok':True}
class ChangePassword(BaseModel):
    current: str = Field(max_length=128)
    new: str = Field(min_length=10,max_length=128)
@router.post('/password')
def change_password(body:ChangePassword,response:Response,user:User=Depends(identity),db:DB=Depends(get_db)):
    if not password_ok(user.password_hash,body.current): raise HTTPException(400,'Current password is incorrect.')
    user.password_hash=hasher.hash(body.new)
    db.execute(delete(Session).where(Session.user_id==user.id))
    db.commit()
    response.delete_cookie('placement_session',path='/',secure=settings.cookie_secure,samesite=settings.cookie_samesite)
    return {'ok':True}
