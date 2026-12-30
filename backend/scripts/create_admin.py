"""Create an ADMIN account. Run from backend/:  python -m scripts.create_admin"""
import getpass
import os
import sys

from sqlalchemy import select

from app.core.security import hash_password
from app.core.account_codes import validate_email
from app.db import SessionLocal
from app.models import User


def main():
    name = input("Admin name: ").strip()
    try: email = validate_email(input("Admin email: "))
    except ValueError as e: sys.exit(str(e))
    if not name or len(name)>120: sys.exit("Name must contain 1-120 characters.")
    password = getpass.getpass("Password (min 12 chars): ")
    if len(password) < 12 or len(password) > 64 or len(password.encode("utf-8")) > 72:
        sys.exit("Password must be 12-64 characters.")
    with SessionLocal() as db:
        if db.scalar(select(User).where(User.email == email)):
            sys.exit("A user with that email already exists.")
        db.add(User(name=name, email=email, password_hash=hash_password(password), role="ADMIN"))
        db.commit()
    print("Admin created.")


def bootstrap():
    """Optional first cloud admin, configured only through private environment variables."""
    email = os.environ.get("INKWELL_ADMIN_EMAIL", "").strip()
    password = os.environ.get("INKWELL_ADMIN_PASSWORD", "")
    if not email and not password:
        return
    email = validate_email(email)
    if not 12 <= len(password) <= 64 or len(password.encode("utf-8")) > 72:
        raise RuntimeError("Set a valid 12-64 character admin password.")
    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.email == email))
        if existing:
            if existing.role != "ADMIN":
                raise RuntimeError("Bootstrap email already belongs to a non-admin account.")
            return
        db.add(User(name="Inkwell Editor", email=email, password_hash=hash_password(password), role="ADMIN"))
        db.commit()
    print("Initial editorial account created; remove bootstrap password from deployment settings.")


if __name__ == "__main__":
    main()
