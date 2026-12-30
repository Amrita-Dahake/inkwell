import sys
from sqlalchemy import select
from app.models import User
from app.core.account_codes import issue, validate_email, find_user
from app.db import SessionLocal

def main(purpose):
    role = "ADMIN" if purpose=="INVITE" else input("Account type (author/editorial): ").strip().lower()
    if purpose != "INVITE":
        role={"author":"AUTHOR","editorial":"ADMIN","admin":"ADMIN"}.get(role)
        if not role: sys.exit("Please enter author or editorial.")
    try: email=validate_email(input("Account email: "))
    except ValueError as e: sys.exit(str(e))
    with SessionLocal() as db:
        user=find_user(db,email,role)
        if purpose=="INVITE" and db.scalar(select(User).where(User.email==email)):
            sys.exit("This email already has an Inkwell account. Use a different email for the invited editor.")
        if purpose=="RESET" and (not user or not user.is_active): sys.exit("No active account found for this portal.")
        code=issue(db,purpose,email,role,user.user_id if user else None,minutes=30)
        db.commit()
    print("\nOne-time private code (expires in 30 minutes):\n"+code)
    print("Paste it into the matching Inkwell form. Do not share it publicly.")
