"""Local-only administrator provisioning; public registration never assigns admin."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from sqlalchemy import select
from app.db import SessionLocal,User
p=argparse.ArgumentParser();p.add_argument('email');a=p.parse_args()
with SessionLocal() as db:
    user=db.scalar(select(User).where(User.email==a.email.strip().lower()))
    if not user:raise SystemExit('Register this account first.')
    user.role='admin';db.commit();print('Administrator role assigned to the existing account.')
