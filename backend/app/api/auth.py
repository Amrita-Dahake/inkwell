import logging
import smtplib
import ssl
from datetime import timedelta
from email.message import EmailMessage
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.auth.deps import get_current_user
from app.core.security import DUMMY_HASH, create_access_token, hash_password, verify_password
from app.core.account_codes import email_key, validate_email, issue, consume, find_user, now
from app.core.config import settings
from app.db import get_db
from app.models import AuthorProfile, User, AuthCode
from app.schemas import LoginIn, RegisterIn, EditorialRegisterIn, TokenOut, UserOut, ResetRequest, ResetIn, ChangePasswordIn

router = APIRouter(prefix="/auth", tags=["auth"])
log = logging.getLogger(__name__)

def token(user):
    return TokenOut(access_token=create_access_token(user.user_id,user.session_version), user=UserOut.model_validate(user))

def validate_address(email):
    try: return validate_email(email)
    except ValueError as exc: raise HTTPException(422,str(exc)) from exc

def new_account(db,data,role):
    email=validate_address(data.email)
    if db.scalar(select(User).where(User.email==email)):
        raise HTTPException(409,"This email is already registered. Each email can have only one account.")
    user=User(name=data.name,email=email,password_hash=hash_password(data.password),role=role)
    db.add(user)
    try:
        db.flush()
        if role=="AUTHOR": db.add(AuthorProfile(user_id=user.user_id))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409,"This email is already registered. Each email can have only one account.")
    return token(user)

@router.post("/register",response_model=TokenOut,status_code=201)
def register(data:RegisterIn,db:Session=Depends(get_db)):
    return new_account(db,data,"AUTHOR")

@router.post("/editorial-register",response_model=TokenOut,status_code=201)
def editorial_register(data:EditorialRegisterIn,db:Session=Depends(get_db)):
    email=validate_address(data.email)
    if not consume(db,data.code,"INVITE",email,"ADMIN"):
        raise HTTPException(400,"Invalid, expired or used editorial invitation.")
    return new_account(db,data,"ADMIN")

@router.post("/login",response_model=TokenOut)
def login(data:LoginIn,db:Session=Depends(get_db)):
    user=find_user(db,data.email,data.role)
    ok=verify_password(data.password,user.password_hash if user else DUMMY_HASH)
    if not user or not ok or not user.is_active:
        raise HTTPException(401,"Incorrect email or password for this portal.")
    return token(user)

@router.get("/me", response_model=UserOut)
def me(user:User=Depends(get_current_user)):
    return user

def mail_enabled():
    return bool(settings.smtp_host and settings.smtp_from)

def deliver_code(email,role,code):
    msg=EmailMessage()
    msg["From"]=settings.smtp_from
    msg["To"]=email
    msg["Subject"]="Inkwell password recovery"
    msg.set_content(f"Password reset code for your {role.lower()} account:\n\n{code}\n\nExpires in 30 minutes. Enter it on the Inkwell reset page. If you did not request this, ignore this message.")
    try:
        ctx=ssl.create_default_context()
        client=(smtplib.SMTP_SSL(settings.smtp_host,settings.smtp_port,timeout=15,context=ctx)
                if settings.smtp_ssl else smtplib.SMTP(settings.smtp_host,settings.smtp_port,timeout=15))
        with client:
            if not settings.smtp_ssl: client.starttls(context=ctx)
            if settings.smtp_user: client.login(settings.smtp_user,settings.smtp_password)
            client.send_message(msg)
    except Exception:
        log.warning("Password recovery email delivery failed.")

@router.get("/recovery-mode")
def recovery_mode():
    return {"email_enabled":mail_enabled()}

@router.post("/forgot-password",status_code=202)
def forgot(data:ResetRequest,tasks:BackgroundTasks,db:Session=Depends(get_db)):
    # Generic response; never expose account existence, code or email credentials.
    email=validate_address(data.email)
    if mail_enabled():
        user=find_user(db,email,data.role)
        if user and user.is_active:
            recent=db.scalar(select(AuthCode.id).where(AuthCode.user_id==user.user_id,
                AuthCode.purpose=="RESET",AuthCode.created_at>now()-timedelta(minutes=2)).limit(1))
            if not recent:
                code=issue(db,"RESET",email,data.role,user.user_id)
                db.commit()
                tasks.add_task(deliver_code,email,data.role,code)
    return {"message":"If recovery email is configured and the account exists, a code will be sent. Local demo: ask the owner for a recovery code."}

def replace_password(db,user,password):
    if user.role=="ADMIN" and len(password)<12:
        raise HTTPException(422,"Editorial passwords need at least 12 characters.")
    user.password_hash=hash_password(password)
    user.session_version+=1
    db.execute(update(AuthCode).where(AuthCode.user_id==user.user_id,
        AuthCode.purpose=="RESET",AuthCode.used_at.is_(None)).values(used_at=now()))
    db.commit()

@router.post("/reset-password")
def reset_password(data:ResetIn,db:Session=Depends(get_db)):
    user=find_user(db,data.email,data.role)
    if not user or not user.is_active or not consume(db,data.code,"RESET",data.email,data.role,user.user_id):
        raise HTTPException(400,"Invalid, expired or used recovery code.")
    replace_password(db,user,data.password)
    return {"message":"Password updated. Please log in again."}

@router.post("/change-password")
def change_password(data:ChangePasswordIn,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    if not verify_password(data.current_password,user.password_hash):
        raise HTTPException(400,"Current password is incorrect.")
    replace_password(db,user,data.password)
    return {"message":"Password changed. Please log in again."}
