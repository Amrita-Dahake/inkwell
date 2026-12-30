"""Single-use, scoped recovery/invitation codes. Never store raw codes."""
import hashlib
import re
import secrets
from datetime import datetime, timedelta, timezone
from sqlalchemy import select, update
from app.models import AuthCode, User

def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)

def email_key(email):
    return email.strip().lower()

def validate_email(email):
    email = email_key(email)
    if len(email) > 255 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        raise ValueError("Enter a valid email address.")
    return email

def digest(code):
    return hashlib.sha256(code.strip().encode("utf-8")).hexdigest()

def issue(db, purpose, email, role, user_id=None, minutes=30):
    email = validate_email(email)
    stamp=now()
    # Reissuing a code invalidates older unused codes for this exact purpose/account.
    db.execute(update(AuthCode).where(AuthCode.email==email, AuthCode.role==role,
        AuthCode.purpose==purpose, AuthCode.used_at.is_(None)).values(used_at=stamp))
    raw=secrets.token_urlsafe(32)
    db.add(AuthCode(digest=digest(raw), purpose=purpose, email=email, role=role, user_id=user_id,
        created_at=stamp, expires_at=stamp+timedelta(minutes=minutes)))
    return raw

def consume(db, code, purpose, email, role, user_id=None):
    stamp=now()
    result=db.execute(update(AuthCode).where(AuthCode.digest==digest(code),
        AuthCode.email==email_key(email), AuthCode.purpose==purpose, AuthCode.role==role,
        AuthCode.user_id==user_id, AuthCode.used_at.is_(None), AuthCode.expires_at>stamp).values(used_at=stamp))
    return result.rowcount == 1

def find_user(db,email,role):
    return db.scalar(select(User).where(User.email==email_key(email),User.role==role))
