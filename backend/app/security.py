import hashlib, secrets, time
from collections import defaultdict, deque
from threading import Lock
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session as DB
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from .db import get_db, Session, User
hasher = PasswordHasher()
DUMMY_HASH = hasher.hash(secrets.token_urlsafe(32))
def digest(value): return hashlib.sha256(value.encode()).hexdigest()
def password_ok(encoded, password):
    try: return hasher.verify(encoded, password)
    except (VerificationError, InvalidHashError): return False
def identity(request: Request, db: DB = Depends(get_db)):
    token = request.cookies.get('placement_session', '')
    session = db.get(Session, digest(token))
    if not session or session.expires < time.time(): raise HTTPException(401, 'Please sign in.')
    if request.method not in ('GET','HEAD','OPTIONS') and not secrets.compare_digest(request.headers.get('x-csrf-token',''), session.csrf):
        raise HTTPException(403, 'Invalid CSRF token. Refresh and try again.')
    user = db.get(User, session.user_id)
    if not user: raise HTTPException(401, 'Please sign in.')
    return user

def admin(user: User = Depends(identity)):
    if user.role != 'admin': raise HTTPException(403, 'Administrator access required.')
    return user

_attempts = defaultdict(deque)
_lock = Lock()
def limit(request: Request, bucket='auth', maximum=12, window=300):
    key = (request.client.host if request.client else 'local', bucket)
    now = time.monotonic()
    with _lock:
        for old in list(_attempts):
            if not _attempts[old] or _attempts[old][-1] < now-window: del _attempts[old]
        q = _attempts[key]
        while q and q[0] < now-window: q.popleft()
        if len(q) >= maximum: raise HTTPException(429, 'Too many attempts. Please try again later.')
        q.append(now)
