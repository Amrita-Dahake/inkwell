from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db import get_db
from app.models import User

bearer = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    unauthorized = HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated",
                                 headers={"WWW-Authenticate": "Bearer"})
    if creds is None:
        raise unauthorized
    decoded = decode_access_token(creds.credentials)
    user = db.get(User, decoded[0]) if decoded else None
    if user is None or not user.is_active or user.session_version != decoded[1]:
        raise unauthorized
    return user


def require_role(role: str):
    """The role is checked against the database row, never against anything the client sends."""
    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role != role:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "You do not have access to this resource")
        return user
    return checker


require_author = require_role("AUTHOR")
require_admin = require_role("ADMIN")
